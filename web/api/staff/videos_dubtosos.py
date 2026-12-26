"""Staff: YouTube videos still sitting on several songs.

What the rule could not decide (`ingesta.videos_compartits`). Each row
shows the video's own title and length next to each song's, and one
click leaves it on a single song — or on none.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.request import Request
from rest_framework.response import Response

from ingesta.videos_compartits import assigna, decideix, videos_compartits
from music.audit import log_staff_action
from music.models import Canco
from web.api.staff._common import IsStaff


@api_view(["GET"])
@permission_classes([IsStaff])
def videos_dubtosos_list(request: Request) -> Response:
    from ingesta.clients import youtube as yt

    compartits = videos_compartits()
    try:
        detalls = yt.video_detalls(list(compartits)) if compartits else {}
    except Exception:  # noqa: BLE001 — the list is still useful without titles
        detalls = {}
    files = []
    for video_id, cancons in compartits.items():
        d = detalls.get(video_id) or {}
        _, com = decideix(video_id, d or None, cancons)
        files.append(
            {
                "video_id": video_id,
                "titol": d.get("title", ""),
                "durada": d.get("durada"),
                "canal": d.get("canal", ""),
                "motiu": com,
                "cancons": [
                    {
                        "pk": c.pk,
                        "nom": c.nom,
                        "artista": c.artista.nom,
                        "durada": (c.durada_ms or 0) // 1000 or None,
                        "data": (
                            c.data_llancament.isoformat() if c.data_llancament else None
                        ),
                        "art_track": c.youtube_video_id == video_id,
                        "verificada": c.verificada and c.activa,
                    }
                    for c in cancons
                ],
            }
        )
    return Response({"results": files})


@api_view(["POST"])
@permission_classes([IsStaff])
def video_dubtos_assignar(request: Request) -> Response:
    """Body: {video_id, canco} — `canco` null leaves it on no song."""
    data = request.data or {}
    video_id = (data.get("video_id") or "").strip()
    if video_id not in videos_compartits():
        return Response({"error": "Aquest vídeo ja no és compartit."}, status=400)
    canco = get_object_or_404(Canco, pk=data["canco"]) if data.get("canco") else None
    perden = assigna(video_id, canco)
    log_staff_action(
        request, "canco_edit", target=canco, video_id=video_id, n_perden=perden
    )
    return Response({"ok": True, "perden": perden})
