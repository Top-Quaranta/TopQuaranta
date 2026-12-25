"""Fill `Album.label` (the record label) from Deezer.

The artist-albums listing the ingest reads does not carry the label —
only `/album/<id>` does — so every album was stored without one. This
walks albums with an empty label, newest first, one Deezer call each.

    python manage.py omplir_segells [--limit 200]

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

import logging

from django.core.management.base import BaseCommand

from ingesta.clients import deezer
from music.models import Album

logger = logging.getLogger(__name__)

# ponytail: sentinel for «asked, Deezer has none / album gone», so the
# nightly run moves on instead of asking for the same albums forever.
SENSE_SEGELL = "?"


class Command(BaseCommand):
    help = "Omple el segell dels àlbums que no en tenen, des de Deezer."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=200)

    def handle(self, *args, **opts):
        pendents = (
            Album.objects.filter(label="", descartat=False)
            .exclude(deezer_id__isnull=True)
            .order_by("-data_llancament", "-pk")[: opts["limit"]]
        )
        omplits = buits = 0
        for album in pendents:
            if deezer.quota_exhausted():
                break
            label = deezer.get_album_label(album.deezer_id)
            if label is None:  # transient failure: try again another night
                continue
            Album.objects.filter(pk=album.pk).update(label=label or SENSE_SEGELL)
            omplits += bool(label)
            buits += not label
        self.stdout.write(f"Segells: {omplits} omplits, {buits} sense segell a Deezer.")
