"""Print the personal claim link of an artist (to send by Instagram DM).

    python manage.py enllac_reclama <slug> [<slug> ...] [--any 2026]

The link opens the artist's year page; signing up from it makes that
person the verified manager (`web/api/compte_views/reclama.py`). Valid
60 days. Send it ONLY to the artist's own account: opening it is the proof.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from music.models import Artista
from web.api.compte_views.reclama import token_reclama


class Command(BaseCommand):
    help = "Imprimeix l'enllaç personal de reclamació d'un o més artistes."

    def add_arguments(self, parser):
        parser.add_argument("slugs", nargs="+")
        parser.add_argument("--any", type=int, default=None)

    def handle(self, *args, **opts):
        year = opts["any"] or timezone.localdate().year
        for slug in opts["slugs"]:
            a = Artista.objects.filter(slug=slug, aprovat=True).first()
            if a is None:
                raise CommandError(f"Artista no trobat o no aprovat: {slug}")
            self.stdout.write(
                f"{a.nom}\t{settings.SITE_URL}/any/{year}/{a.slug}"
                f"?reclama={token_reclama(a)}"
            )
