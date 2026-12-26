"""Staff: YouTube videos whose song is still in doubt.

What neither the rule nor the assisted pass settled
(`music.VideoPerAparellar`), plus the one kind of sharing the database
cannot forbid (`ingesta.videos_compartits.creuats`). Each row shows the
video's title, length and album next to the candidate songs, and one
click leaves it on a single song — or on none.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.request import Request
from rest_framework.response import Response

from ingesta.aparellament_youtube import titol_base
from ingesta.videos_compartits import assigna, creuats
from music.audit import log_staff_action
from music.models import Canco, VideoPerAparellar
from web.api.staff._common import IsStaff


def _canco(c: Canco, video_id: str) -> dict:
    return {
        "pk": c.pk,
        "nom": c.nom,
        "artista": c.artista.nom,
        "album": c.album.nom if c.album_id else "",
        "durada": (c.durada_ms or 0) // 1000 or None,
        "data": c.data_llancament.isoformat() if c.data_llancament else None,
        "art_track": c.youtube_video_id == video_id,
        "verificada": c.verificada and c.activa,
    }


@api_view(["GET"])
@permission_classes([IsStaff])
def videos_dubtosos_list(request: Request) -> Response:
    files = []
    for d in VideoPerAparellar.objects.filter(resolt_at__isnull=True).select_related(
        "artista"
    ):
        base = titol_base(d.titol)
        cancons = [
            c
            for c in Canco.objects.filter(artista=d.artista).select_related(
                "artista", "album"
            )
            if titol_base(c.nom) == base
        ]
        files.append(
            {
                "video_id": d.video_id,
                "titol": d.titol,
                "durada": d.durada,
                "album": d.album,
                "motiu": d.motiu,
                "cancons": [_canco(c, d.video_id) for c in cancons],
            }
        )
    for video_id, cancons in creuats().items():
        files.append(
            {
                "video_id": video_id,
                "titol": "",
                "durada": None,
                "album": "",
                "motiu": "és l'Art Track d'una cançó i un vídeo de canal d'una altra",
                "cancons": [_canco(c, video_id) for c in cancons],
            }
        )
    return Response({"results": files})


@api_view(["POST"])
@permission_classes([IsStaff])
def video_dubtos_assignar(request: Request) -> Response:
    """Body: {video_id, canco} — `canco` null = of none of our songs."""
    data = request.data or {}
    video_id = (data.get("video_id") or "").strip()
    obert = VideoPerAparellar.objects.filter(
        video_id=video_id, resolt_at__isnull=True
    ).exists()
    if not obert and video_id not in creuats():
        return Response({"error": "Aquest vídeo no està en dubte."}, status=400)
    canco = get_object_or_404(Canco, pk=data["canco"]) if data.get("canco") else None
    assigna(video_id, canco)
    log_staff_action(request, "canco_edit", target=canco, video_id=video_id)
    return Response({"ok": True})
