"""Settling the videos the rule could not, and the one kind of sharing
the database cannot forbid.

«A video belongs to one song» is a constraint on each table
(`canco_art_track_unic`, `carril_youtube_video_unic`). What a constraint
cannot see is a video that is one song's Art Track and another's lane:
`creuats()` finds those. `assigna` is the single way a video is put on a
song by hand — from the assisted pass or from `/staff/videos-dubtosos`.

(The 165 videos that sat on several songs before 2026-12-26 were
repaired with the rule in `ingesta.aparellament_youtube`; the one-off
command that did it is in the git history, #660.)

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from music.models import Canco, CancoYouTubeVideo, VideoPerAparellar


def creuats() -> dict[str, list[Canco]]:
    """`{video_id: [art-track song, lane song…]}` for videos that are one
    song's Art Track and a different song's lane."""
    art = {
        c.youtube_video_id: c
        for c in Canco.objects.exclude(youtube_video_id="").filter(
            youtube_video_id__in=CancoYouTubeVideo.objects.values("video_id")
        )
    }
    out: dict[str, list[Canco]] = {}
    for r in CancoYouTubeVideo.objects.filter(video_id__in=list(art)).select_related(
        "canco__artista"
    ):
        if r.canco_id != art[r.video_id].pk:
            out[r.video_id] = [art[r.video_id], r.canco]
    return out


@transaction.atomic
def assigna(video_id: str, canco: Canco | None) -> None:
    """Leave `video_id` on `canco` alone — on nobody when None — and close
    the doubt about it. On a song without an Art Track it becomes its Art
    Track; on one that already has another, a lane."""
    for c in Canco.objects.filter(youtube_video_id=video_id):
        if canco is None or c.pk != canco.pk:
            c.youtube_video_id = ""
            c.youtube_match = ""
            c.youtube_matched_at = None
            c.youtube_publicat_at = None
            c.youtube_cercat_at = None  # searched again: it may have its own
            c.save(
                update_fields=[
                    "youtube_video_id",
                    "youtube_match",
                    "youtube_matched_at",
                    "youtube_publicat_at",
                    "youtube_cercat_at",
                ]
            )
    carrils = CancoYouTubeVideo.objects.filter(video_id=video_id)
    (carrils.exclude(canco=canco) if canco is not None else carrils).delete()
    if canco is not None:
        canco.refresh_from_db()
        if canco.youtube_video_id == video_id:
            carrils.filter(canco=canco).delete()  # never both on one song
        elif not canco.youtube_video_id:
            carrils.filter(canco=canco).delete()
            canco.youtube_video_id = video_id
            canco.youtube_match = Canco.MATCH_MANUAL
            canco.youtube_matched_at = timezone.now()
            canco.save(
                update_fields=[
                    "youtube_video_id",
                    "youtube_match",
                    "youtube_matched_at",
                ]
            )
        else:
            CancoYouTubeVideo.objects.get_or_create(canco=canco, video_id=video_id)
    VideoPerAparellar.objects.filter(video_id=video_id, resolt_at__isnull=True).update(
        resolt_at=timezone.now()
    )
