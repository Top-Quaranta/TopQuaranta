"""Put every YouTube video that sits on several songs back on one.

    python manage.py reparar_videos_compartits [--apply]

DRY-RUN by default: prints what the rule decides and what it cannot.
Costs one YouTube quota unit per 50 shared videos. Safe to re-run: once
a video is on one song it is no longer listed. The doubts stay as they
are and show up at /staff/videos-dubtosos.

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

from collections import Counter

from django.core.management.base import BaseCommand

from ingesta.clients import youtube as yt
from ingesta.videos_compartits import repara, videos_compartits


class Command(BaseCommand):
    help = "Deixa cada vídeo de YouTube compartit en una sola cançó."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")

    def handle(self, *args, **opts):
        compartits = videos_compartits()
        if not compartits:
            self.stdout.write("Cap vídeo compartit.")
            return
        detalls = yt.video_detalls(list(compartits))
        res = repara(detalls, aplica=opts["apply"])
        per_com = Counter(r["com"] for r in res["resolts"])
        self.stdout.write(
            f"{len(compartits)} vídeos compartits: {len(res['resolts'])} "
            f"decidits ({dict(per_com)}), {len(res['dubtes'])} dubtosos."
        )
        for d in res["dubtes"]:
            self.stdout.write(f"  dubte: {d['video_id']} «{d['titol']}» — {d['com']}")
        if not opts["apply"]:
            self.stdout.write("(dry-run: res no s'ha tocat; --apply per aplicar)")
