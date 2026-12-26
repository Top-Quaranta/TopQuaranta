"""Weekly YouTube views for a song, computed honestly.

Lives here and not in the report because two implementations of the same
delta is how they drift, and this one has already been wrong twice:

1. `SenyalYouTube.views` is the **sum of every lane** of a song (the
   auto-generated Art Track plus whatever videos of the artist's own
   channel got matched). When a lane is added the sum jumps by the new
   video's lifetime count. Andreu Valor went from 140 views with one
   video to 88.450 with four in a night; read as a week that is 103.048
   views against 17 real ones, and it put him top of the Valencian chart.
2. Guarding on the **count** of lanes is not enough. If one small video
   leaves and a big one arrives the count does not move and the jump
   still lands (Miquel, 2026-08-18).

3. The same video matched to several **editions of one song** (remix,
   live, remaster) gave each of them the full week: two or three chart
   entries from one audience. A video now counts for one song only
   (`_propietari_de_cada_video`).

So the delta is the **sum of per-video differences** over the videos
present in both snapshots. A video contributes nothing the day it
appears — there is no baseline for it — and everything it earns from
then on. One that disappears stops contributing without subtracting
what it had accumulated.

`views_per_video` carries that detail since 2026-08-19. Rows written
before have only the total, and fall back to the count check, which is
equivalent for a single-lane song.

# Spec: docs/architecture/ranking.md
"""

from __future__ import annotations

import datetime
from collections import defaultdict

from django.db.models import Min

from music.models import Canco
from ranking.models import SenyalYouTube

# Same slack the Last.fm delta uses: a missing day must not blank the
# week. `ranking.algorisme._WEEK_WINDOW_DAYS` is the sibling constant.
MARGE_DIES = 3


def dies_de_dades(today: datetime.date) -> int | None:
    """Days of per-video history, or None if there is none at all yet.

    Only snapshots carrying `views_per_video` count. Rows written before
    2026-08-19 have the total alone, and a total cannot tell a week of
    views from a lane arriving — which is the whole reason the detail
    exists. Counting them would date the history from a moment when it
    could not answer the question.
    """
    primera = (
        SenyalYouTube.objects.filter(error=False)
        .exclude(views_per_video={})
        .aggregate(Min("data"))["data__min"]
    )
    return None if primera is None else (today - primera).days


def actiu(today: datetime.date, dies_minims: int) -> bool:
    """Whether YouTube has enough history to be a second source.

    This is deliberately **not** a switch someone flips. The question
    "can we use it yet" has a factual answer — how many days of usable
    history exist — and reading it costs one indexed aggregate. A switch
    would only add a second thing to be wrong: a day when the data is
    ready and the flag is off, or the reverse.

    What the threshold buys is the rescale. The weekly delta is
    `delta × 7 / span`; with a base 4 days old that inflates by 75 %. At
    7 days every song photographed daily has a base exactly a week back,
    so the number measures a week instead of extrapolating one.
    """
    dies = dies_de_dades(today)
    return dies is not None and dies >= dies_minims


def _propietari_de_cada_video(fotos: dict, today: datetime.date) -> dict[str, int]:
    """`{video_id: canco_id}` for the videos more than one song carries.

    The same recording gets re-issued — a remix, a live take, a
    remaster, a version with a guest — and every edition is matched to
    the same YouTube video. Counted per song, one week of views became
    two or three chart entries (Siderland, 2026-12-14: «Tutu Turú» at #1
    and #18 of the same chart with identical views). So a video's views
    go to ONE song: the earliest released among those competing here,
    lowest pk on a tie — the original, not whichever edition is newest.
    """
    cancons_per_video: dict[str, list[int]] = defaultdict(list)
    for canco_id, dies_fotos in fotos.items():
        if today in dies_fotos:
            for video in dies_fotos[today][2]:
                cancons_per_video[video].append(canco_id)
    compartits = {v: ids for v, ids in cancons_per_video.items() if len(ids) > 1}
    if not compartits:
        return {}
    dates = dict(
        Canco.objects.filter(
            pk__in={i for ids in compartits.values() for i in ids}
        ).values_list("pk", "data_llancament")
    )
    return {
        video: min(ids, key=lambda i: (dates.get(i) or datetime.date.max, i))
        for video, ids in compartits.items()
    }


def visualitzacions_setmanals(
    canco_ids, today: datetime.date, *, dies: int = 7
) -> dict[int, float]:
    """`{canco_id: visualitzacions de la setmana}`, rescaled to `dies`.

    Songs with no comparable pair of snapshots are simply absent from
    the result — never present with a zero, which would be a claim we
    cannot make.

    One exception needs no pair: an Art Track **published less than
    `dies` days ago**. Its whole counter was earned inside the window,
    so today's reading alone is the week — a fact, not an estimate, and
    never rescaled. Without it a premiere waited four days for a
    baseline and missed its first Saturday. The evidence is the video's
    own publication date (`Canco.youtube_publicat_at`), which a re-issue
    riding an old video does not have. Only the Art Track lane: we hold
    no publication date for the artist's own videos, so those keep the
    per-video delta and a clip arriving this week still brings nothing.
    """
    objectiu = today - datetime.timedelta(days=dies)
    des_de = objectiu - datetime.timedelta(days=MARGE_DIES)
    fins_a = objectiu + datetime.timedelta(days=MARGE_DIES)

    fotos: dict[int, dict[datetime.date, tuple]] = defaultdict(dict)
    for s in SenyalYouTube.objects.filter(
        canco_id__in=canco_ids,
        error=False,
        data__gte=des_de,
        data__lte=today,
        views__isnull=False,
    ).only("canco_id", "data", "views", "n_videos", "views_per_video"):
        fotos[s.canco_id][s.data] = (s.views, s.n_videos, s.views_per_video or {})

    # {canco_id: video_id of an Art Track born inside the window}
    art_track_fresc = dict(
        Canco.objects.filter(
            pk__in=list(fotos),
            youtube_publicat_at__gt=objectiu,
            youtube_publicat_at__lte=today,
        )
        .exclude(youtube_video_id="")
        .values_list("pk", "youtube_video_id")
    )

    propietari = _propietari_de_cada_video(fotos, today)

    out: dict[int, float] = {}
    for canco_id, dies_fotos in fotos.items():
        if today not in dies_fotos:
            continue
        total_avui, carrils_avui, detall_avui = dies_fotos[today]
        if detall_avui:
            # A video shared with another edition of the song counts for
            # one of them only; a song left with no video of its own has
            # no views to claim.
            detall_avui = {
                v: n
                for v, n in detall_avui.items()
                if propietari.get(v, canco_id) == canco_id
            }
            if not detall_avui:
                continue

        # The fresh Art Track counts whole and is then set aside, so the
        # delta below can neither count it twice nor rescale it.
        fresc = None
        vid_fresc = art_track_fresc.get(canco_id)
        if vid_fresc and vid_fresc in detall_avui:
            fresc = float(detall_avui[vid_fresc])

        candidates = [d for d in dies_fotos if des_de <= d <= fins_a]
        base = (
            min(candidates, key=lambda d: abs((d - objectiu).days))
            if candidates
            else None
        )
        span = (today - base).days if base else 0
        if span <= 0:
            if fresc is not None:
                out[canco_id] = fresc
            continue

        total_base, carrils_base, detall_base = dies_fotos[base]
        detall_base = {
            v: n
            for v, n in detall_base.items()
            if propietari.get(v, canco_id) == canco_id
        }

        if detall_avui and detall_base:
            comuns = (set(detall_avui) & set(detall_base)) - {
                vid_fresc if fresc is not None else None
            }
            if not comuns:
                if fresc is not None:
                    out[canco_id] = fresc
                continue
            delta = sum(
                detall_avui[v] - detall_base[v]
                for v in comuns
                if detall_avui[v] >= detall_base[v]
            )
        elif fresc is not None:
            # No per-video detail at the base: the total cannot tell the
            # fresh video's views from the rest, so it stands alone.
            out[canco_id] = fresc
            continue
        else:
            # Pre-2026-08-19 rows: only the total. Demand the same lane
            # count at both ends — weaker, but it is what the history
            # written before the detail existed can support.
            if carrils_avui != carrils_base or total_avui < total_base:
                continue
            delta = total_avui - total_base

        out[canco_id] = (fresc or 0.0) + delta * dies / span
    return out
