"""Videos that sit on more than one song, and putting each back on one.

The invariant is «a video belongs to one song» (see
`ingesta.aparellament_youtube`). This module finds what breaks it —
as an Art Track (`Canco.youtube_video_id`), as a lane of the band's own
channel (`CancoYouTubeVideo`), or one of each — and repairs it: decide
the owner by rule when the rule can tell, leave the rest listed as
doubts for the assisted pass and the staff queue.

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

from collections import defaultdict

from django.db import transaction

from ingesta.aparellament_youtube import tria_canco, tria_edicio_del_videoclip
from music.models import Canco, CancoYouTubeVideo


def videos_compartits() -> dict[str, list[Canco]]:
    """`{video_id: [songs holding it]}` for every video on 2+ songs."""
    per_video: dict[str, dict[int, Canco]] = defaultdict(dict)
    for c in Canco.objects.exclude(youtube_video_id="").select_related("artista"):
        per_video[c.youtube_video_id][c.pk] = c
    for r in CancoYouTubeVideo.objects.select_related("canco__artista"):
        per_video[r.video_id][r.canco_id] = r.canco
    return {
        v: sorted(cs.values(), key=lambda c: c.pk)
        for v, cs in per_video.items()
        if len(cs) > 1
    }


def _treu_art_track(canco: Canco) -> None:
    canco.youtube_video_id = ""
    canco.youtube_match = ""
    canco.youtube_matched_at = None
    canco.youtube_publicat_at = None
    # Searched again from scratch: its own Art Track may well exist.
    canco.youtube_cercat_at = None
    canco.save(
        update_fields=[
            "youtube_video_id",
            "youtube_match",
            "youtube_matched_at",
            "youtube_publicat_at",
            "youtube_cercat_at",
        ]
    )


@transaction.atomic
def assigna(video_id: str, canco: Canco | None) -> int:
    """Leave `video_id` on `canco` alone (on nobody when None). The kind
    of link the owner already had is kept: an Art Track stays an Art
    Track, a lane stays a lane. Returns how many songs lost it."""
    perden = 0
    era_art_track = Canco.objects.filter(youtube_video_id=video_id).exists()
    for c in Canco.objects.filter(youtube_video_id=video_id):
        if canco is None or c.pk != canco.pk:
            _treu_art_track(c)
            perden += 1
    carrils = CancoYouTubeVideo.objects.filter(video_id=video_id)
    if canco is not None:
        carrils = carrils.exclude(canco=canco)
    perden += carrils.count()
    carrils.delete()
    if canco is None:
        return perden
    canco.refresh_from_db()
    te_art = canco.youtube_video_id == video_id
    te_carril = CancoYouTubeVideo.objects.filter(canco=canco, video_id=video_id)
    if te_art:
        te_carril.delete()  # never both on the same song
    elif not te_carril.exists():
        if era_art_track and not canco.youtube_video_id:
            canco.youtube_video_id = video_id
            canco.youtube_match = Canco.MATCH_MANUAL
            canco.save(update_fields=["youtube_video_id", "youtube_match"])
        else:
            CancoYouTubeVideo.objects.create(canco=canco, video_id=video_id)
    return perden


def decideix(video_id: str, detall: dict | None, cancons: list[Canco]) -> tuple:
    """`(canco, how)` for one shared video; `canco` None = a doubt."""
    if not detall:
        return None, "YouTube ja no té aquest vídeo"
    if len({c.artista_id for c in cancons}) > 1:
        return None, "cançons d'artistes diferents"
    es_art_track = any(c.youtube_video_id == video_id for c in cancons)
    if es_art_track:
        # Judged against every song of the artist: the real owner may be
        # an edition that never got the video.
        totes = list(Canco.objects.filter(artista_id=cancons[0].artista_id))
        return tria_canco(detall["title"], detall["durada"], totes)
    return tria_edicio_del_videoclip(detall["title"], cancons), "videoclip"


def repara(detalls: dict[str, dict], *, aplica: bool) -> dict:
    """Decide every shared video with the rule. `detalls` comes from
    `ingesta.clients.youtube.video_detalls`."""
    resolts, dubtes = [], []
    for video_id, cancons in videos_compartits().items():
        canco, com = decideix(video_id, detalls.get(video_id), cancons)
        fila = {
            "video_id": video_id,
            "titol": (detalls.get(video_id) or {}).get("title", ""),
            "cancons": [c.pk for c in cancons],
            "com": com,
        }
        if canco is None:
            dubtes.append(fila)
            continue
        fila["propietaria"] = canco.pk
        resolts.append(fila)
        if aplica:
            assigna(video_id, canco)
    return {"resolts": resolts, "dubtes": dubtes}
