"""List the live songs whose recording is older than its release date.

Report only: it changes nothing. Applying the original date is a
separate decision, because `netejar_caducades` physically deletes a song
the night its date falls out of the window.

    detectar_reedicions              # every live song, asks Deezer per ISRC
    detectar_reedicions --sense-deezer   # only what we already hold

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

import datetime
from collections import Counter, defaultdict

from django.core.management.base import BaseCommand

from ingesta.caducitat import caducitat_cutoff
from ingesta.clients import deezer
from ingesta.reedicions import data_original
from music.models import Canco
from ranking.models import TopSetmanal


def _titol(nom: str) -> str:
    return " ".join(nom.casefold().split())


class Command(BaseCommand):
    help = "Informa de les cançons vives que són reedicions (no canvia res)."

    def add_arguments(self, parser):
        parser.add_argument("--sense-deezer", action="store_true")

    def handle(self, *args, **opts) -> None:
        avui = datetime.date.today()
        tall = caducitat_cutoff()
        vives = list(
            Canco.objects.filter(
                verificada=True, activa=True, data_llancament__gte=tall
            ).select_related("artista")
        )
        germanes: dict[tuple, list[tuple]] = defaultdict(list)
        for pk, a, nom, ll in Canco.objects.filter(
            artista_id__in={c.artista_id for c in vives},
            data_llancament__isnull=False,
        ).values_list("pk", "artista_id", "nom", "data_llancament"):
            germanes[(a, _titol(nom))].append((ll, pk))
        darrera = TopSetmanal.objects.order_by("-setmana").values_list(
            "setmana", flat=True
        )[:1]
        al_top: dict[int, list[str]] = defaultdict(list)
        for cid, t, p in TopSetmanal.objects.filter(
            setmana__in=darrera, posicio__lte=40
        ).values_list("canco_id", "territori", "posicio"):
            al_top[cid].append(f"{t} {p}")

        senyals: Counter = Counter()
        caduquen = 0
        files = []
        for c in vives:
            pista = c.youtube_publicat_at
            if isinstance(pista, datetime.datetime):
                pista = pista.date()
            altres = [
                ll for ll, pk in germanes[(c.artista_id, _titol(c.nom))] if pk != c.pk
            ]
            r = data_original(
                c.data_llancament,
                isrc=c.isrc,
                deezer_per_isrc=(
                    None
                    if opts["sense_deezer"]
                    else deezer.get_release_date_by_isrc(c.isrc)
                ),
                pista_youtube=pista,
                germana=min(altres) if altres else None,
                avui=avui,
            )
            if r is None:
                continue
            original, senyal = r
            senyals[senyal] += 1
            caduca = original < tall
            caduquen += caduca
            files.append((c, original, senyal, caduca))

        for c, original, senyal, caduca in sorted(
            files, key=lambda f: (f[0].artista.nom, f[0].nom)
        ):
            self.stdout.write(
                f"{c.pk}\t{c.artista.nom} — {c.nom}\t{c.data_llancament} → "
                f"{original}\t{senyal}\t{'CADUCA' if caduca else 'baixa'}"
                f"\t{', '.join(al_top.get(c.pk, []))}"
            )
        self.stdout.write(
            f"Vives: {len(vives)} · reedicions: {len(files)} · "
            f"caducarien: {caduquen} · per senyal: {dict(senyals)}"
        )
