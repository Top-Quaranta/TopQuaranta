"""Deciding pending songs from the Spotify work list («les 25 de hui»).

Staff listens to the playlist in their own Spotify. Between two syncs:

  * a song REMOVED from the playlist            → rejected;
  * a song LISTENED to (30 s+) and still there  → approved;
  * anything else                               → stays pending.

It runs at the start of the work list's sync, before the playlist is
rewritten, and compares the playlist now with what the last sync pushed
(`SpotifyPlaylist.ultim_contingut`). Without the two read scopes Spotify
answers 403 and nothing is decided: the page /staff/avui keeps working.

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

import logging

import requests
from django.db import transaction

from music.audit import log_staff_action
from music.models import Canco, SpotifyPlaylist
from music.services import aprovar_canco, rebutjar_canco

logger = logging.getLogger(__name__)


def decidir_des_de_la_llista(client, pl: SpotifyPlaylist) -> dict | None:
    """Apply staff's gestures on the playlist. Returns the counts, or
    None when there was nothing to compare or Spotify would not let us
    read (missing scope, outage): never a guess."""
    empeses = [(int(pk), sid) for pk, sid in (pl.ultim_contingut or [])]
    if not empeses or pl.last_sync_at is None:
        return None
    try:
        ara = set(client.playlist_track_ids(pl.spotify_playlist_id))
        escoltades = client.recently_played_ids(int(pl.last_sync_at.timestamp() * 1000))
    except requests.RequestException as exc:
        logger.info("[spotify-decidir] sense lectura (%s): no es decideix res", exc)
        return None
    if not ara:
        # An emptied (or deleted) playlist is not twenty-five rejections.
        logger.warning("[spotify-decidir] la llista és buida: no es decideix res")
        return None

    pendents = {
        c.pk: c
        for c in Canco.objects.filter(
            pk__in=[pk for pk, _ in empeses], verificada=False, activa=True
        ).select_related("artista")
    }
    res = {"aprovades": 0, "rebutjades": 0}
    for pk, sid in empeses:
        canco = pendents.get(pk)
        if canco is None:  # already decided somewhere else
            continue
        with transaction.atomic():
            if sid not in ara:
                rebutjar_canco(canco, "desvincular_canco")
                log_staff_action(None, "canco_rebutjar", target=canco, via="spotify")
                res["rebutjades"] += 1
            elif sid in escoltades:
                aprovar_canco(canco)
                log_staff_action(None, "canco_aprovar", target=canco, via="spotify")
                res["aprovades"] += 1
    return res
