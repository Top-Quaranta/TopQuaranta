"""Recompute the weekly index (`ranking/index.py`).

# Spec: docs/architecture/ranking.md
"""

from django.core.management.base import BaseCommand

from ranking import index


class Command(BaseCommand):
    help = "Recalcula l'índex setmanal (visualitzacions, cançons noves, debuts)."

    def handle(self, *args, **options):
        for f in index.calcular():
            self.stdout.write(
                f"{f.setmana}  vistes={f.visualitzacions}  "
                f"mesurades={f.cancons_mesurades}  noves={f.cancons_noves}  "
                f"debuts={f.artistes_debut}"
            )
