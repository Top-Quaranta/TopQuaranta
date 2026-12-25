"""Weekly mail: what the week's tops say about a managed artist.

Reads the already computed `TopSetmanal` (never touches ranking) for the
latest week and, per artist, collects: new entries in every top (Global
and each territori), a new number 1, and weeks-in-the-top milestones.
One mail per manager, artist and week. Whoever proposed the artist is
told the first time it ever charts — unless that person is also its
manager, who already gets the manager mail.

Safety: DRY-RUN BY DEFAULT (`--send` to mail); idempotent through
`AvisTopEnviat(artista, setmana)` and the `AvisEnviat` ledger; only
users with `PerfilUsuari.vol_avis_top=True`.

# Spec: docs/architecture/comptes.md
"""

from __future__ import annotations

import datetime
import logging
from collections import defaultdict

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from comptes import avisos
from comptes.models import AvisTopEnviat
from ranking.models import TopSetmanal
from social.narrative.utils import TERRITORI_DE
from web.api.top_views import _prev_week_positions

logger = logging.getLogger(__name__)

TERRITORI = "PPCC"  # the Global top fixes which week is "the latest"
FITES_SETMANES = (5, 10, 20, 30, 40, 52)


def _nom_top(territori: str) -> str:
    # PPCC is shown as «Global» everywhere (never "PPCC" to a reader); the
    # rest reuse the social captions' forms so the preposition contracts
    # («del País Valencià», «de les Illes Balears»).
    if territori == "PPCC":
        return "top global"
    return f"top {TERRITORI_DE.get(territori, "d'altres territoris")}"


def noticies_de_la_setmana(setmana: datetime.date) -> dict[int, dict]:
    """artista_id → {artista, entrades, numeros1, fita, primer_top}."""
    out: dict[int, dict] = {}
    files = (
        TopSetmanal.objects.filter(setmana=setmana)
        .select_related("canco__artista")
        .order_by("territori", "posicio")
    )
    prev_by_terr: dict[str, dict[int, int]] = {}
    per_artista = defaultdict(list)
    for f in files:
        if f.canco_id and f.canco.artista_id:
            per_artista[f.canco.artista_id].append(f)
    for artista_id, rows in per_artista.items():
        entrades, numeros1 = [], []
        for f in rows:
            prev = prev_by_terr.setdefault(
                f.territori, _prev_week_positions(f.territori, setmana)
            )
            item = {
                "top": _nom_top(f.territori),
                "canco": f.canco.nom,
                "posicio": f.posicio,
            }
            if f.canco_id not in prev:
                entrades.append(item)
            if f.posicio == 1 and prev.get(f.canco_id) != 1:
                numeros1.append(item)
        setmanes = (
            TopSetmanal.objects.filter(
                canco__artista_id=artista_id, setmana__lte=setmana
            )
            .values("setmana")
            .distinct()
            .count()
        )
        out[artista_id] = {
            "artista": rows[0].canco.artista,
            "entrades": entrades,
            "numeros1": numeros1,
            "fita": setmanes if setmanes in FITES_SETMANES else None,
            "primer_top": setmanes == 1,
        }
    return out


class Command(BaseCommand):
    help = (
        "Avisa per email els gestors (i qui va proposar l'artista) del que "
        "diuen els tops de la setmana. DRY-RUN per defecte; --send per enviar."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--setmana",
            type=str,
            default="",
            help="ISO Monday (YYYY-MM-DD) de la setmana del top. Per defecte, "
            "l'última setmana amb TopSetmanal de PPCC.",
        )
        parser.add_argument(
            "--send",
            action="store_true",
            help="Envia de debò. Sense aquest flag, només informa (dry-run).",
        )

    def _resolve_setmana(self, raw: str) -> datetime.date:
        if raw:
            try:
                d = datetime.date.fromisoformat(raw)
            except ValueError as e:
                raise CommandError(f"Data invàlida: {raw} ({e})")
            if d.weekday() != 0:
                raise CommandError(f"{d} no és dilluns (weekday={d.weekday()}).")
            return d
        latest = (
            TopSetmanal.objects.filter(territori=TERRITORI)
            .order_by("-setmana")
            .values_list("setmana", flat=True)
            .first()
        )
        if latest is None:
            raise CommandError("No hi ha cap TopSetmanal de PPCC.")
        return latest

    def handle(self, *args, **opts):
        send = bool(opts["send"])
        setmana = self._resolve_setmana(opts["setmana"])
        noticies = noticies_de_la_setmana(setmana)
        top_url = f"{settings.SITE_URL}/top"
        gestors_n = proposants_n = 0

        for artista_id, n in noticies.items():
            artista = n["artista"]
            gestors = avisos.gestors_de(artista)
            te_noticia = n["entrades"] or n["numeros1"] or n["fita"]
            ja = AvisTopEnviat.objects.filter(artista=artista, setmana=setmana).exists()
            if te_noticia and gestors and not ja:
                for u in gestors:
                    self.stdout.write(f"  gestor: {u.email} ← «{artista.nom}»")
                    if send and avisos.envia(
                        u,
                        "top",
                        f"{artista_id}:{setmana}",
                        f"TopQuaranta · {artista.nom} al top d'aquesta setmana",
                        "comptes/email_gestor_avis_top.html",
                        {**n, "artista_nom": artista.nom, "top_url": top_url},
                    ):
                        gestors_n += 1
                if send:
                    AvisTopEnviat.objects.get_or_create(
                        artista=artista, setmana=setmana
                    )

            if n["primer_top"]:
                # A proposer who also manages the artist already got the
                # manager mail: never both.
                gestor_ids = {u.pk for u in gestors}
                for u in avisos.proposants_de(artista):
                    if u.pk in gestor_ids:
                        continue
                    self.stdout.write(f"  proposant: {u.email} ← «{artista.nom}»")
                    if send and avisos.envia(
                        u,
                        "primer_top",
                        str(artista_id),
                        f"TopQuaranta · {artista.nom}, que vas proposar, ha entrat al top",
                        "comptes/email_proposant_primer_top.html",
                        {
                            "artista_nom": artista.nom,
                            "entrades": n["entrades"],
                            "top_url": top_url,
                            "artista_url": f"{settings.SITE_URL}/artista/{artista.slug}",
                        },
                    ):
                        proposants_n += 1

        verb = "enviats" if send else "(dry-run) cap enviat"
        self.stdout.write(
            self.style.SUCCESS(
                f"Setmana {setmana}: {verb} — gestors {gestors_n}, proposants {proposants_n}."
            )
        )
        if not send:
            self.stdout.write(
                self.style.NOTICE("DRY-RUN: cap email enviat. Usa --send.")
            )
