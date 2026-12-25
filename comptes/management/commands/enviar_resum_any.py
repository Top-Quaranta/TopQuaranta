"""Once a year: what the tops said about a managed artist.

Only artists that charted at least one week of the year get it. Read-only
over `TopSetmanal`; one mail per manager, artist and year (`AvisEnviat`).

# Spec: docs/architecture/comptes.md
"""

from __future__ import annotations

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from comptes import avisos
from comptes.management.commands.enviar_avisos_top import _nom_top
from ranking.models import TopSetmanal


def resum(artista, year: int) -> dict | None:
    files = list(
        TopSetmanal.objects.filter(
            canco__artista=artista, setmana__year=year
        ).select_related("canco")
    )
    if not files:
        return None
    millor = min(files, key=lambda f: (f.posicio, f.territori != "PPCC"))
    return {
        "setmanes": len({f.setmana for f in files}),
        "cancons": len({f.canco_id for f in files}),
        "numeros1": len({f.setmana for f in files if f.posicio == 1}),
        "millor_posicio": millor.posicio,
        "millor_canco": millor.canco.nom,
        "millor_top": _nom_top(millor.territori),
    }


class Command(BaseCommand):
    help = "Envia als gestors el resum de l'any del seu artista als tops."

    def add_arguments(self, parser):
        parser.add_argument("--any", type=int, default=None)
        parser.add_argument(
            "--send",
            action="store_true",
            help="Envia de debò. Sense aquest flag, només informa (dry-run).",
        )

    def handle(self, *args, **opts):
        year = opts["any"] or timezone.localdate().year
        send = bool(opts["send"])
        enviats = 0
        for ua in avisos.gestors_verificats():
            r = resum(ua.artista, year)
            if r is None:
                continue
            self.stdout.write(f"  {ua.usuari.email} ← «{ua.artista.nom}»: {r}")
            if send and avisos.envia(
                ua.usuari,
                "resum_any",
                f"{ua.artista_id}:{year}",
                f"TopQuaranta · el {year} de {ua.artista.nom}",
                "comptes/email_gestor_resum_any.html",
                {
                    **r,
                    "any": year,
                    "artista_nom": ua.artista.nom,
                    "artista_url": f"{settings.SITE_URL}/artista/{ua.artista.slug}",
                },
            ):
                enviats += 1
        self.stdout.write(self.style.SUCCESS(f"Resums {year} enviats: {enviats}"))
        if not send:
            self.stdout.write(self.style.NOTICE("Sense --send: no s'envia res."))
