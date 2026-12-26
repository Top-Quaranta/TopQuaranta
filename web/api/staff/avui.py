"""Staff: «les 25 de hui» — the day's share of pending songs, to listen
to and decide one after another.

A queue nobody empties is worse than a small daily habit: about 22 songs
a working day need a person (2026-12), so the page serves 25, the ones
that can still chart first. It shows no classifier output on purpose:
each decision should be a clean label.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

from django.db.models import F, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.request import Request
from rest_framework.response import Response

from music.constants import MOTIU_AUTO_WHISPER, MOTIUS_FORA_ENTRENAMENT
from music.models import Canco, HistorialRevisio
from web.api.staff._common import IsStaff

OBJECTIU = 25
AUTOMATICS = (*MOTIUS_FORA_ENTRENAMENT, MOTIU_AUTO_WHISPER)


def fetes_avui() -> int:
    """Songs a person decided today (automatic decisions do not count)."""
    return (
        HistorialRevisio.objects.filter(created_at__date=timezone.localdate())
        .exclude(motiu__in=AUTOMATICS)
        .count()
    )


def cua_del_dia():
    """Pending songs of approved artists, most worth deciding first:
    those that already have a YouTube video (they can enter a top this
    week), then the most recently released."""
    return (
        Canco.objects.filter(verificada=False, activa=True, artista__aprovat=True)
        .select_related("artista", "album")
        .annotate(te_video=Q(youtube_video_id__gt=""))
        .order_by(
            F("te_video").desc(),
            F("data_llancament").desc(nulls_last=True),
            "-pk",
        )
    )


@api_view(["GET"])
@permission_classes([IsStaff])
def avui(request: Request) -> Response:
    """Today's progress and the next songs. `?n=` asks for more than
    what is left of the daily goal (after the 25, keep going)."""
    fetes = fetes_avui()
    qs = cua_del_dia()
    falten = max(OBJECTIU - fetes, 0)
    n = min(int(request.GET.get("n") or falten or 0), 100)
    return Response(
        {
            "objectiu": OBJECTIU,
            "fetes": fetes,
            "cua": qs.count(),
            "results": [
                {
                    "pk": c.pk,
                    "nom": c.nom,
                    "artista": c.artista.nom,
                    "artista_slug": c.artista.slug,
                    "album": c.album.nom if c.album_id else "",
                    "imatge_url": c.album.imatge_url if c.album_id else "",
                    "data": (
                        c.data_llancament.isoformat() if c.data_llancament else None
                    ),
                    "youtube_video_id": c.youtube_video_id or "",
                    "deezer_id": c.deezer_id,
                }
                for c in qs[:n]
            ],
        }
    )


@api_view(["GET"])
@permission_classes([IsStaff])
def canco_preview(request: Request, pk: int) -> Response:
    """A fresh 30-second preview: Deezer's preview links are signed and
    expire, so the stored one is often dead by the time staff listens."""
    from ingesta.clients import deezer

    canco = get_object_or_404(Canco, pk=pk)
    url = ""
    if canco.deezer_id:
        data = deezer._get(f"{deezer.API_BASE}/track/{canco.deezer_id}") or {}
        url = data.get("preview") or ""
    return Response({"preview_url": url or canco.preview_url or ""})
