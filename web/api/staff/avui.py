"""Staff: «les 25 de hui» — the day's share of pending songs, to listen
to and decide one after another.

A queue nobody empties is worse than a small daily habit: about 22 songs
a working day need a person (2026-12), so the page serves 25, the ones
that can still chart first. It shows no classifier output on purpose:
each decision should be a clean label.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.request import Request
from rest_framework.response import Response

from music.constants import MOTIU_AUTO_WHISPER, MOTIUS_FORA_ENTRENAMENT
from music.models import Canco, HistorialRevisio, SpotifyPlaylist
from music.services import cua_del_dia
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


def _pot_decidir_a_spotify() -> bool:
    from ingesta.clients.spotify import UserSpotifyClient
    from music.models import SpotifyAuth

    auth = SpotifyAuth.load()
    concedits = set((auth.scope if auth else "").split())
    return set(UserSpotifyClient.SCOPES_DECIDIR) <= concedits


def _url_llista() -> str:
    pl = SpotifyPlaylist.objects.filter(
        kind=SpotifyPlaylist.KIND_NOVETATS_PER_VERIFICAR
    ).first()
    if pl is None or not pl.spotify_playlist_id:
        return ""
    return f"https://open.spotify.com/playlist/{pl.spotify_playlist_id}"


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
            # The same songs, in the same order, as a Spotify playlist to
            # listen to anywhere (synced every two hours).
            "spotify_url": _url_llista(),
            # True once staff has re-authorised Spotify with the two read
            # scopes: removing a song from the playlist rejects it, and
            # listening to it without removing it approves it.
            "decidir_a_spotify": _pot_decidir_a_spotify(),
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
