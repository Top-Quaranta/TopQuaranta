"""Deciding pending songs from the Spotify work list.

Staff listens to the playlist in their own Spotify, in order. Between
two syncs:

  * a song LISTENED to (Spotify logged the play)   → approved;
  * a song REMOVED from the playlist               → rejected;
  * a song SKIPPED — not logged, still there, and
    sitting between listened ones in list order    → rejected;
  * anything after the last listened song          → stays pending.

Spotify only logs plays that ran most of the track, so skipping at 0:40
leaves no trace: the skip is inferred from position. The songs above the
first listened one count as skipped only when staff was already working
down the list at the previous sync (`darrera_escolta_at` is recent) —
someone who starts at song 12 has not judged the first eleven.

It runs at the start of the work list's sync, before the playlist is
rewritten, and compares the playlist now with what the last sync pushed
(`SpotifyPlaylist.ultim_contingut`). Without the two read scopes Spotify
answers 403 and nothing is decided: the page /staff/avui keeps working.

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

import datetime
import logging

import requests
from django.db import transaction
from django.utils import timezone

from music.audit import log_staff_action
from music.models import Canco, SpotifyPlaylist
from music.services import aprovar_canco, rebutjar_canco

logger = logging.getLogger(__name__)


# How long after the last listen the top of the list still counts as
# «already gone through» (one work session, with a sync in the middle).
SESSIO = datetime.timedelta(hours=4)


def decidir_des_de_la_llista(client, pl: SpotifyPlaylist) -> dict | None:
    """Apply staff's gestures on the playlist. Returns the counts, or
    None when there was nothing to compare or Spotify would not let us
    read (missing scope, outage): never a guess."""
    empeses = [(int(pk), sid) for pk, sid in (pl.ultim_contingut or [])]
    if not empeses or pl.last_sync_at is None:
        return None
    try:
        ara = set(client.playlist_track_ids(pl.spotify_playlist_id))
        escoltades = client.recently_played(int(pl.last_sync_at.timestamp() * 1000))
    except requests.RequestException as exc:
        logger.info("[spotify-decidir] sense lectura (%s): no es decideix res", exc)
        return None
    if not ara:
        # An emptied (or deleted) playlist is not fifty rejections.
        logger.warning("[spotify-decidir] la llista és buida: no es decideix res")
        return None

    # Positions (list order) of the songs listened to in this window.
    sonades = [i for i, (_, sid) in enumerate(empeses) if sid in escoltades]
    en_sessio = (
        pl.darrera_escolta_at is not None
        and timezone.now() - pl.darrera_escolta_at <= SESSIO
    )
    primera = 0 if en_sessio else (sonades[0] if sonades else 0)
    ultima = sonades[-1] if sonades else -1

    pendents = {
        c.pk: c
        for c in Canco.objects.filter(
            pk__in=[pk for pk, _ in empeses], verificada=False, activa=True
        ).select_related("artista")
    }
    res = {"aprovades": 0, "rebutjades": 0, "saltades": 0}
    for i, (pk, sid) in enumerate(empeses):
        canco = pendents.get(pk)
        if canco is None:  # already decided somewhere else
            continue
        if sid in escoltades and sid in ara:
            gest = "escoltada"
        elif sid not in ara:
            gest = "treta"
        elif primera <= i < ultima:
            gest = "saltada"
        else:
            continue
        with transaction.atomic():
            if gest == "escoltada":
                aprovar_canco(canco)
                log_staff_action(None, "canco_aprovar", target=canco, via="spotify")
                res["aprovades"] += 1
            else:
                rebutjar_canco(canco, "desvincular_canco")
                log_staff_action(
                    None, "canco_rebutjar", target=canco, via="spotify", gest=gest
                )
                res["rebutjades"] += 1
                res["saltades"] += gest == "saltada"
    if sonades:
        pl.darrera_escolta_at = timezone.now()
        pl.save(update_fields=["darrera_escolta_at"])
    return res
