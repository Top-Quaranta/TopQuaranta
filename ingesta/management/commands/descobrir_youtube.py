"""Resolve artists to their YouTube Topic channel and match their tracks.

The expensive half of the YouTube integration: `search.list` costs 100
of the 10.000 daily quota units. Three phases share the budget, cheap
work before expensive work:

  1. artists with in-window tracks and no Topic channel yet (one search
     each; VAL / BAL first, they are the thinnest);
  2. the official channels staff confirmed (a unit or two each);
  3. one search per ARTIST with songs that still have no Art Track,
     newest release first — the only way to find one since YouTube
     stopped listing a Topic channel's videos (2026-11). A channel with
     more videos than one page is then asked song by song.

Matching is deliberately conservative. An Art Track title comes from
the distributor's delivery, so an exact match on the normalised title
is strong evidence; anything softer is left for staff rather than
guessed, because a wrong match doesn't look wrong — it looks like a
song nobody plays. ponytail: exact-title only for now — it covered 76% of the recon
sample, and the `MATCH_DURADA` path costs a `videos.list` per candidate.
Wire it once the misses are shown to be title variants rather than
tracks the artist simply never released to YouTube.

    python manage.py descobrir_youtube [--budget N] [--limit N] [--dry-run]

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

import datetime
import logging
import re

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db.models import Count, Q
from django.utils import timezone

from ingesta.aparellament_youtube import (
    NO_ES_NOSTRE,
    tria_canco,
    tria_edicio_del_videoclip,
)
from ingesta.clients import youtube as yt
from ingesta.titols import normalize_track
from music.constants import DIES_CADUCITAT
from music.models import Artista, Canco, CancoYouTubeVideo, VideoPerAparellar

logger = logging.getLogger(__name__)

# Leave room for the daily stats poll (~60 units) and a margin, so a
# discovery run can never starve the signal it exists to feed.
DEFAULT_BUDGET = 9_000

# Re-probing an artist we already failed to find costs another 100 units,
# so a miss is remembered for this long before we try again. New releases
# create Topic channels, hence not "never".
REINTENT_DIES = 30


def _norm(s: str) -> str:
    return normalize_track(s or "").lower().strip()


# What may legitimately trail a song title on a band's own channel.
# Anything else means the title is a different song that merely contains
# ours as a substring.
# Whitespace alone must NOT qualify, or "Oxitocina" swallows "Oxitocina i
# Dopamina". After the title there has to be a real separator or a known
# decoration word.
_SEPARADOR_INICIAL = re.compile(r"^[\s\-–—|·:,]+")

_DECORACIO = re.compile(
    r"^\s*(?:[\-–—|·:,(\[]|"
    r"(?:ft|feat|featuring|amb|with|videoclip|video|vídeo|audio|àudio|"
    r"official|oficial|lyric|letra|directe|live|prod|remix|"
    r"acustic|acústic|clip|hd|4k)\b)",
    re.I,
)


def _conte_titol(titol_video: str, titol_canco: str, artista: str) -> bool:
    """True when the video is *this* song, not one that merely contains it.

    Word boundaries are not enough: "Llibertat" is a whole word inside
    "Buscant la llibertat", and that false match is exactly the shape
    this project decided to refuse rather than accept. The rule is that
    the song title must sit at the START of the title (after an optional
    leading artist name) and be followed only by decoration — a
    separator, a known tag, or the artist's own name.

        "auxili tarrinetes al sol ft dj trapella"  → accepted
        "exorcisme katta lana"                     → accepted
        "buscant la llibertat"   (not at start)    → refused
        "oxitocina i dopamina"   (real other song) → refused
    """
    candidats = [titol_video]
    if artista and titol_video.startswith(artista):
        # Prefix only, and once: a blanket replace also eats the artist
        # name where it belongs to the song — "Malalts · Som Malalts"
        # would lose the very words it needs to match.
        candidats.append(titol_video[len(artista) :])

    for cand in candidats:
        resta = _SEPARADOR_INICIAL.sub("", re.sub(r"\s+", " ", cand)).strip()
        if not resta.startswith(titol_canco):
            continue
        cua = resta[len(titol_canco) :]
        if cua.strip() == "":
            return True
        # The artist's name is legitimate decoration on either side.
        neta = _SEPARADOR_INICIAL.sub("", cua)
        if artista and neta.startswith(artista):
            # "Baby Toca'm · Katta Lana, Brauer": once the artist's own
            # name follows the title, what trails is a credit list, so we
            # stop policing it. The name is the evidence.
            return True
        if _DECORACIO.match(cua):
            return True
    return False


def _cua(limit: int | None) -> list[Artista]:
    """Artists still needing a Topic channel, VAL / BAL first."""
    today = timezone.localdate()
    cutoff = today - datetime.timedelta(days=DIES_CADUCITAT)
    reintent = timezone.now() - datetime.timedelta(days=REINTENT_DIES)

    pendents = Artista.objects.filter(youtube_channel_id="").filter(
        Q(youtube_checked_at__isnull=True) | Q(youtube_checked_at__lt=reintent)
    )

    en_finestra = Canco.objects.filter(
        verificada=True, activa=True, data_llancament__gte=cutoff
    )

    def _ordena(qs):
        return list(
            qs.annotate(n=Count("cancons", distinct=True))
            .order_by("-n", "pk")
            .distinct()
        )

    vist: set[int] = set()
    cua: list[Artista] = []
    for tram in (
        pendents.filter(territoris__codi__in=["VAL", "BAL"], cancons__in=en_finestra),
        pendents.filter(cancons__in=en_finestra),
    ):
        for a in _ordena(tram):
            if a.pk in vist:
                continue
            vist.add(a.pk)
            cua.append(a)
            if limit and len(cua) >= limit:
                return cua
    return cua


# An Art Track is generated a day or two after release, so a fresh song
# that misses is worth asking about again soon; an older one that misses
# probably has none, and each question costs 100 units.
CANCO_FRESCA_DIES = 14
REINTENT_CANCO_FRESCA_DIES = 2
# Past this age a miss is final: an Art Track that has not appeared in
# three months will not, and ~1.000 old songs re-asked monthly would cost
# a third of the daily quota for ever. Staff can still paste a link.
CANCO_RECENT_DIES = 90


def _cancons_sense_art_track() -> list[Canco]:
    """In-window songs with no Art Track whose artist has a Topic channel.

    Newest release first: they are the ones the chart is missing. Until
    2026-11 this was done per ARTIST for one unit, by listing the Topic
    channel's uploads playlist. YouTube stopped serving that playlist
    ("cannot be found", `videoCount` 0 on every Topic channel) and from
    2026-11-05 not one new song was matched: 0 of the 233 released in
    the following month had an Art Track (2026-12-03). The search index
    still finds them: one `search.list` per artist, see `handle`.

    A miss is remembered (`youtube_cercat_at`) so it is not paid for
    again every night: retried after 2 days while the release is fresh,
    monthly up to 90 days, never after. Songs staff marked as reviewed
    are left alone.
    """
    ara = timezone.now()
    avui = timezone.localdate()
    cutoff = avui - datetime.timedelta(days=DIES_CADUCITAT)
    fresca = avui - datetime.timedelta(days=CANCO_FRESCA_DIES)
    return list(
        Canco.objects.filter(
            verificada=True,
            activa=True,
            data_llancament__gte=cutoff,
            youtube_video_id="",
            youtube_revisat=False,
        )
        .exclude(artista__youtube_channel_id="")
        .filter(
            Q(youtube_cercat_at__isnull=True)
            | Q(
                data_llancament__gte=fresca,
                youtube_cercat_at__lt=ara
                - datetime.timedelta(days=REINTENT_CANCO_FRESCA_DIES),
            )
            | Q(
                data_llancament__gte=avui - datetime.timedelta(days=CANCO_RECENT_DIES),
                youtube_cercat_at__lt=ara - datetime.timedelta(days=REINTENT_DIES),
            )
        )
        .select_related("artista")
        .order_by("-data_llancament", "pk")
    )


def _amb_canal_oficial() -> list[Artista]:
    """Artists whose official channel should be (re-)enumerated today.

    Scoped to in-window songs: the seeder filled 1.382 channels but most
    belong to artists with nothing eligible, and scanning those would be
    pure quota burn. Ordered so the least-covered artists go first when
    the budget runs short.
    """
    cutoff = timezone.localdate() - datetime.timedelta(days=DIES_CADUCITAT)
    return list(
        Artista.objects.exclude(youtube_canal_oficial="")
        .filter(
            cancons__verificada=True,
            cancons__activa=True,
            cancons__data_llancament__gte=cutoff,
        )
        .annotate(n_videos=Count("cancons__youtube_videos", distinct=True))
        .order_by("n_videos", "pk")
        .distinct()
    )


class Command(BaseCommand):
    help = "Descobreix el canal Topic de YouTube dels artistes i aparella les cançons."

    def add_arguments(self, parser):
        parser.add_argument("--budget", type=int, default=DEFAULT_BUDGET)
        parser.add_argument("--limit", type=int, default=None)
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **opts) -> None:
        if not settings.YOUTUBE_API_KEY:
            self.stdout.write(self.style.WARNING("YOUTUBE_API_KEY buit; no faig res."))
            return

        budget = opts["budget"]
        dry = opts["dry_run"]
        cua = _cua(opts["limit"])
        self.stdout.write(
            f"Artistes a la cua: {len(cua)} · pressupost {budget} unitats"
        )

        gastat = 0
        trobats = 0
        sense = 0
        repassades = 0
        aparellades_oficial = 0
        try:
            for artista in cua:
                if gastat + yt.COST_SEARCH + 2 * yt.COST_LIST > budget:
                    self.stdout.write("Pressupost exhaurit per avui.")
                    break
                if dry:
                    self.stdout.write(f"  [dry] {artista.nom}")
                    gastat += yt.COST_SEARCH
                    continue

                channel = yt.find_topic_channel(artista.nom)
                gastat += yt.COST_SEARCH
                artista.youtube_checked_at = timezone.now()
                if not channel:
                    sense += 1
                    artista.save(update_fields=["youtube_checked_at"])
                    continue

                artista.youtube_channel_id = channel
                artista.save(update_fields=["youtube_channel_id", "youtube_checked_at"])
                trobats += 1
                # Its songs get their Art Track in the per-song phase
                # below: a Topic channel no longer lists its videos.

                # Second lane: the artist's OWN channel, but only when a
                # human has designated it. Never guessed — see the field
                # comment on `Artista.youtube_canal_oficial`.
                if artista.youtube_canal_oficial:
                    gastat += self._carril_oficial(artista)
            # Second phase: enumerate OFFICIAL channels. Before the
            # per-song searches on purpose: it costs units, they cost
            # hundreds, and whatever runs last is what a short budget
            # starves. Decoupled from
            # discovery on purpose — a channel confirmed from the staff
            # queue (or the seeder) lands AFTER the artist's Topic pass,
            # and without this loop it would never be scanned: the day the
            # first 58 confirmations were applied, exactly 1 video had
            # been matched. Daily re-scan is the feature, not waste: bands
            # post the videoclip days after the release, and
            # `get_or_create` keeps it idempotent.
            for artista in _amb_canal_oficial():
                cost_estimat = yt.COST_LIST * 8
                if gastat + cost_estimat > budget:
                    self.stdout.write("Pressupost exhaurit (carril oficial).")
                    break
                if dry:
                    continue
                gastat += self._carril_oficial(artista)
                aparellades_oficial += self._aparella_oficial_count
            # Third phase: the Art Track of each song that still lacks
            # one. The queue is per song (newest release first) but the
            # question is per ARTIST: one title-less search lists the
            # Topic channel's newest videos and matches every pending
            # song of theirs at once. Only a channel too big for one
            # page is then asked song by song.
            sencer: dict[int, bool] = {}  # artist pk -> the page showed it all
            for canco in _cancons_sense_art_track():
                if dry:
                    continue
                artista = canco.artista
                if artista.pk not in sencer:
                    if gastat + yt.COST_SEARCH > budget:
                        self.stdout.write("Pressupost exhaurit (cerca d'Art Tracks).")
                        break
                    videos = yt.search_channel_videos(artista.youtube_channel_id)
                    gastat += yt.COST_SEARCH
                    sencer[artista.pk] = len(videos) < yt.PAGINA_CERCA
                    if sencer[artista.pk]:
                        # We saw the whole channel, so it answered for
                        # every pending song. Stamped only after the call
                        # returned: a quota death raises above and must
                        # not be recorded as "has none".
                        Canco.objects.filter(
                            artista=artista, youtube_video_id=""
                        ).update(youtube_cercat_at=timezone.now())
                    repassades += self._aparella(artista, videos)
                if sencer[artista.pk]:
                    continue
                if not Canco.objects.filter(pk=canco.pk, youtube_video_id="").exists():
                    continue
                if gastat + yt.COST_SEARCH > budget:
                    self.stdout.write("Pressupost exhaurit (cerca d'Art Tracks).")
                    break
                videos = yt.search_channel_videos(artista.youtube_channel_id, canco.nom)
                gastat += yt.COST_SEARCH
                Canco.objects.filter(pk=canco.pk).update(
                    youtube_cercat_at=timezone.now()
                )
                repassades += self._aparella(artista, videos)
        except yt.QuotaExhausted as exc:
            self.stdout.write(self.style.WARNING(f"Quota de YouTube exhaurida: {exc}"))

        self.stdout.write(
            self.style.SUCCESS(
                f"Canals trobats: {trobats} · sense canal: {sense} · "
                f"cançons aparellades per cerca: {repassades} · "
                f"vídeos del carril oficial: "
                f"{aparellades_oficial} · quota gastada: {gastat}"
            )
        )
        # WORK_DONE protocol: tq-run surfaces this so a run that resolves
        # nothing several days running is visible instead of silently OK.
        self.stdout.write(f"WORK_DONE={trobats + repassades + aparellades_oficial}")

    def _carril_oficial(self, artista: Artista) -> int:
        """Enumerate the official channel and attach its videos.

        Returns the quota spent. Titles here are decorated by the band
        ("AUXILI - TARRINETES AL SOL ft DJ Trapella"), so we look for the
        song title INSIDE the video title rather than requiring equality.
        That is looser than the Art Track rule and it is only safe
        because the channel identity is already settled: within a channel
        we know belongs to this artist, a title containing "Tarrinetes al
        sol" is that song. Across YouTube at large it would not be.
        """
        # Reset first: every early return below must leave the counter in
        # a defined state, or the caller reads the previous artist's.
        self._aparella_oficial_count = 0
        playlist = yt.uploads_playlist(artista.youtube_canal_oficial)
        cost = yt.COST_LIST
        if not playlist:
            return cost
        videos = yt.playlist_videos(playlist)
        cost += yt.COST_LIST * max(1, (len(videos) + 49) // 50)

        cancons = list(Canco.objects.filter(artista=artista))
        ids = [v["video_id"] for v in videos]
        # A video belongs to one song: skip the ones some song already
        # has, as a lane or as its Art Track.
        ocupats = set(
            CancoYouTubeVideo.objects.filter(video_id__in=ids).values_list(
                "video_id", flat=True
            )
        ) | set(
            Canco.objects.filter(youtube_video_id__in=ids).values_list(
                "youtube_video_id", flat=True
            )
        )
        nous = 0
        for v in videos:
            if v["video_id"] in ocupats:
                continue
            titol_norm = _norm(v["title"])
            # Guard against short/common titles swallowing unrelated
            # videos: "Llibertat" must not match "Buscant la llibertat".
            # See _conte_titol.
            possibles = [
                c
                for c in cancons
                if len(_norm(c.nom)) >= 3
                and _conte_titol(titol_norm, _norm(c.nom), _norm(artista.nom))
            ]
            c = tria_edicio_del_videoclip(v["title"], possibles)
            if c is None:
                continue
            CancoYouTubeVideo.objects.create(
                canco=c, video_id=v["video_id"], titol=v["title"][:300]
            )
            nous += 1
        self._aparella_oficial_count = nous
        return cost

    def _aparella(self, artista: Artista, videos: list[dict]) -> int:
        """Link the artist's unmatched tracks to Art Tracks.

        Each video goes to the ONE song it belongs to
        (`ingesta.aparellament_youtube.tria_canco`: full title, album,
        length, first release), judged against every song of the artist —
        so «X (Remix)» goes to the remix even when «X» is the one still
        missing a video. A video already on some song is never given to
        another. What the rule cannot tell is written down as a doubt
        (`VideoPerAparellar`) for the assisted pass and staff, never
        guessed and never silently dropped."""
        cancons = list(Canco.objects.filter(artista=artista).select_related("album"))
        if not any(c.youtube_video_id == "" for c in cancons):
            return 0
        ids = [v["video_id"] for v in videos]
        ocupats = (
            set(
                Canco.objects.filter(youtube_video_id__in=ids).values_list(
                    "youtube_video_id", flat=True
                )
            )
            | set(
                CancoYouTubeVideo.objects.filter(video_id__in=ids).values_list(
                    "video_id", flat=True
                )
            )
            # already asked about (settled or still waiting): not again
            | set(
                VideoPerAparellar.objects.filter(video_id__in=ids).values_list(
                    "video_id", flat=True
                )
            )
        )
        n = 0
        indecisos = []
        for v in videos:
            if v["video_id"] in ocupats:
                continue
            canco, com = tria_canco(v["title"], None, cancons)
            if canco is not None:
                n += self._assigna_art_track(canco, v["video_id"], com)
            elif com not in NO_ES_NOSTRE:
                indecisos.append(v)
        if not indecisos:
            return n
        # Same title on several editions: the video's own length and the
        # album its description names are what can tell them apart.
        detalls = yt.video_detalls([v["video_id"] for v in indecisos])
        for v in indecisos:
            d = detalls.get(v["video_id"]) or {}
            canco, com = tria_canco(
                v["title"], d.get("durada"), cancons, d.get("album", "")
            )
            if canco is not None:
                n += self._assigna_art_track(canco, v["video_id"], com)
            elif com not in NO_ES_NOSTRE:
                VideoPerAparellar.objects.get_or_create(
                    video_id=v["video_id"],
                    defaults={
                        "artista": artista,
                        "titol": v["title"][:300],
                        "durada": d.get("durada"),
                        "album": (d.get("album") or "")[:300],
                        "motiu": com,
                    },
                )
        return n

    def _assigna_art_track(self, canco: Canco, video_id: str, com: str) -> int:
        if canco.youtube_video_id:
            return 0  # its song already has its Art Track
        canco.youtube_video_id = video_id
        canco.youtube_match = (
            Canco.MATCH_EXACTE if com.startswith("títol") else Canco.MATCH_DURADA
        )
        canco.youtube_matched_at = timezone.now()
        canco.save(
            update_fields=["youtube_video_id", "youtube_match", "youtube_matched_at"]
        )
        return 1
