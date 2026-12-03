"""Ranking algorithm v2.0 (2026-04-23).

A Python-first pipeline over the weekly signal. Until 2026-12 the signal
was Last.fm's cumulative playcount (`SenyalDiari`); Last.fm closed its
API and was retired (ADR-0018), so the signal is now YouTube alone.
For each eligible track we compute:

  1. weekly_plays  — views gained this week, summed per video
                     (`ranking.senyal_youtube.visualitzacions_setmanals`).
                     A song without two comparable snapshots is absent,
                     never estimated.
  2. age_factor    — `1 - min(1, (dies / 365)^exponent)` with
                     `exponent_penalitzacio_antiguitat` (default 2.5).
  3. past_top_factor — `max(0, 1 - Σ coef / 2^(posicio-1))` across every
                     prior TopSetmanal row for this (canço, territori)
                     at posicions ≤ 40. Position 1 costs 4%, position 2
                     costs 2%, etc. — accumulates without floor.
  4. Monopoly post-process — after sorting by base_score, apply
                     multiplicative penalties: ×(1 - penalitzacio_album)
                     per earlier track from same album, ×(1 - penalitzacio
                     _artista) per earlier track from same main artist.
                     Re-sort by final score, top 100.

PPCC is still an aggregate across non-PPCC rankings, with a 4% position
penalty per source position and dedup by canço.

ALT is an umbrella for below-threshold optional territoris (CNO / AND /
FRA / ALG / CAR) plus literal ALT (artists from outside the PPCC).
"""

from __future__ import annotations

import logging
import math
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
from statistics import median

from django.db.models import Q

from music.constants import DIES_CADUCITAT
from music.constants import TERRITORIS_AGREGATS as _TERRITORIS_AGREGATS_TUPLE
from music.constants import TERRITORIS_FIXOS as _TERRITORIS_FIXOS_TUPLE
from music.constants import TERRITORIS_OPCIONALS as _TERRITORIS_OPCIONALS_TUPLE
from music.models import Canco
from ranking import senyal_youtube
from ranking.models import ConfiguracioGlobal, TopSetmanal

logger = logging.getLogger(__name__)

# Canonical territori subsets live in music.constants as tuples;
# the algorithm uses set semantics for union / difference, so we
# wrap once here.
TERRITORIS_FIXOS = set(_TERRITORIS_FIXOS_TUPLE)
TERRITORIS_AGREGATS = set(_TERRITORIS_AGREGATS_TUPLE)
TERRITORIS_OPCIONALS = set(_TERRITORIS_OPCIONALS_TUPLE)

# Adaptive soft-cap (2026-06-09). The knee K is derived per territori from
# the median weekly_plays of recently-charting songs, so each territori
# measures its own outliers (CAT charts in the hundreds, VAL/BAL in the
# tens). We read the median over the published-chart head (top N) of the
# last W weeks: the FULL top is dragged down by the near-floor tail, which
# would put the knee too low and compress ordinary hits. Stored on
# TopSetmanal.weekly_plays since this date; before any history exists the
# median query is empty and the configurable floor takes over.
_SOFT_CAP_WINDOW_WEEKS = 10
_SOFT_CAP_TOP_N = 10


def _setmana_en_curs(today: date) -> date:
    """Monday of the week being computed — mirrors `calcular_top`.

    Every TopSetmanal read in the algorithm must exclude it. `calcular_top`
    saves each territori before PPCC aggregates, and PPCC re-runs each
    source territori: without this filter that second run reads the rows
    the first one just wrote, so a song is penalised for the very position
    it is being awarded and the soft-cap knee shifts mid-run. The result
    was a non-idempotent ranking whose published CAT order could invert
    inside PPCC (2026-08-15: Bocc #1 CAT / Rosalía #1 PPCC, both CAT-only).
    """
    return today - timedelta(days=today.weekday())


def territoris_amb_top_propi() -> list[str]:
    """Codis dels territoris que tenen prou cançons per un top propi.

    Sempre: CAT, VAL, BAL, ALT, PPCC.
    Opcionals (CNO / AND / FRA / ALG / CAR) entren si tenen
    `min_cancons_ranking_propi` cançons verificades actives amb
    llançament dins la finestra `DIES_CADUCITAT`.
    """
    config = ConfiguracioGlobal.load()
    threshold = config.min_cancons_ranking_propi
    cutoff = date.today() - timedelta(days=DIES_CADUCITAT)

    result = sorted(TERRITORIS_FIXOS | TERRITORIS_AGREGATS)
    for codi in sorted(TERRITORIS_OPCIONALS):
        count = Canco.objects.filter(
            verificada=True,
            activa=True,
            data_llancament__gte=cutoff,
            artista__territoris__codi=codi,
        ).count()
        if count >= threshold:
            result.append(codi)
    return result


# ── Per-territori computation ─────────────────────────────────────────


def calcular_top_territori(
    territori: str, resultats_previs: dict[str, list[dict]] | None = None
) -> list[dict]:
    """Run the v2.0 ranking for a single territori.

    Returns a list of dicts sorted by posicio ascending:
        {canco_id, score_setmanal, posicio, posicio_anterior,
         canvi_posicio, weekly_plays}.
    Limit: top 100.
    """
    if territori == "PPCC":
        return _calcular_top_ppcc(resultats_previs)

    # ALT collects literal-ALT artists + any optional territori below
    # its own-top threshold.
    if territori == "ALT":
        eligible = set(territoris_amb_top_propi())
        territoris_match = ["ALT"] + sorted(TERRITORIS_OPCIONALS - eligible)
    else:
        territoris_match = [territori]

    cfg = ConfiguracioGlobal.load()
    return _top_for_territoris(
        territori=territori, territoris_match=territoris_match, cfg=cfg
    )


def _top_for_territoris(
    territori: str, territoris_match: list[str], cfg: ConfiguracioGlobal
) -> list[dict]:
    """Core: eligible cançons × weekly_plays × age × past_top, then monopoly."""
    today = date.today()
    cutoff = today - timedelta(days=DIES_CADUCITAT)

    # Cançons whose main artist OR any collaborator lives in any of the
    # matched territoris. `distinct` to avoid dupes from the OR.
    cancons_qs = (
        Canco.objects.filter(
            verificada=True,
            activa=True,
            data_llancament__gte=cutoff,
        )
        .filter(
            Q(artista__territoris__codi__in=territoris_match)
            | Q(artistes_col__territoris__codi__in=territoris_match)
        )
        .select_related("album", "artista")
        .distinct()
    )
    cancons = {c.pk: c for c in cancons_qs}
    if not cancons:
        return []

    # Prior TopSetmanal entries per canço (for the past-top penalty).
    prior_positions_by_canco: dict[int, list[int]] = defaultdict(list)
    for rs_canco_id, rs_pos in TopSetmanal.objects.filter(
        canco_id__in=cancons.keys(),
        territori=territori,
        # PAST tops only — a song must not be penalised for the position
        # it is being given right now (see `_setmana_en_curs`).
        setmana__lt=_setmana_en_curs(today),
        posicio__lte=40,
    ).values_list("canco_id", "posicio"):
        prior_positions_by_canco[rs_canco_id].append(rs_pos)

    # Previous week for canvi_posicio lookup.
    prev_week_positions: dict[int, int] = {}
    prev_setmana = (
        TopSetmanal.objects.filter(territori=territori)
        # Not the week being computed: once `calcular_top` has saved it,
        # "the most recent setmana" IS this one, and the movement column
        # compares the week against itself (every row "="). Console-only
        # today — the API derives movement from its own query — but wrong
        # is wrong.
        .filter(setmana__lt=_setmana_en_curs(today))
        .order_by("-setmana")
        .values_list("setmana", flat=True)
        .first()
    )
    if prev_setmana is not None:
        for c_id, pos in TopSetmanal.objects.filter(
            territori=territori, setmana=prev_setmana
        ).values_list("canco_id", "posicio"):
            prev_week_positions[c_id] = pos

    exp = float(cfg.exponent_penalitzacio_antiguitat)
    coef_top = float(cfg.coeficient_penalitzacio_top)
    pen_album = float(cfg.penalitzacio_album_per_canco)
    pen_artista = float(cfg.penalitzacio_artista_per_canco)
    # Editorial floor, in views: songs below `min_senyal_combinat` don't
    # enter the candidate pool. Deliberately low — a short chart is worse
    # than a chart with a modest tail. If this leaves a territori with
    # <40 candidates the top is shorter — no padding with noise.
    min_plays = int(cfg.min_senyal_combinat or 0)
    # A song with no comparable pair of snapshots is absent from this
    # dict — never a zero, which would be a claim we cannot make.
    yt_views = senyal_youtube.visualitzacions_setmanals(list(cancons.keys()), today)
    # Adaptive outlier knee for this territori (None when the cap is off).
    # Computed once: it depends on the territori's history, not the song.
    soft_cap_knee = _soft_cap_knee(territori, cfg, today)

    rows: list[dict] = []
    for canco in cancons.values():
        plays = yt_views.get(canco.pk, 0.0)

        # Eligibility is judged on RAW plays; the soft cap only reshapes
        # how a song's plays translate into score.
        if plays < min_plays:
            continue

        plays_eff = _apply_soft_cap(plays, soft_cap_knee)
        age_factor = _age_factor(canco.data_llancament, today=today, exponent=exp)
        past_top_factor = _past_top_factor(
            prior_positions_by_canco.get(canco.pk, []), coef_top
        )

        base_score = plays_eff * age_factor * past_top_factor
        if base_score <= 0:
            continue

        rows.append(
            {
                "canco_id": canco.pk,
                "album_id": canco.album_id,
                "artista_id": canco.artista_id,
                # Raw plays: persisted + displayed + feeds the historical
                # median. `weekly_plays_eff` is the capped value scoring used.
                "weekly_plays": plays,
                "weekly_plays_eff": plays_eff,
                "age_factor": age_factor,
                "past_top_factor": past_top_factor,
                "base_score": base_score,
            }
        )

    if not rows:
        return []

    # Sort by base_score DESC so monopoly sees earlier-ranked first.
    rows.sort(key=lambda r: -r["base_score"])

    seen_albums: dict[int, int] = defaultdict(int)
    seen_artists: dict[int, int] = defaultdict(int)
    for r in rows:
        alb_seen = seen_albums[r["album_id"]] if r["album_id"] else 0
        art_seen = seen_artists[r["artista_id"]] if r["artista_id"] else 0
        monopoly = ((1.0 - pen_album) ** alb_seen) * ((1.0 - pen_artista) ** art_seen)
        r["monopoli_factor"] = monopoly
        r["final_score"] = r["base_score"] * monopoly
        if r["album_id"]:
            seen_albums[r["album_id"]] = alb_seen + 1
        if r["artista_id"]:
            seen_artists[r["artista_id"]] = art_seen + 1

    # Monopoly may reorder: sort by final_score and truncate.
    # Also drop anything that rounds to zero (final_score < 1) — see
    # the editorial floor in `min_senyal_combinat` for context. The plays
    # floor catches noise at the input; this catches songs that
    # cleared the plays floor but got crushed by past-top + monopoli.
    rows.sort(key=lambda r: -r["final_score"])
    rows = [r for r in rows if r["final_score"] >= 1.0]
    top = rows[:100]

    results: list[dict] = []
    for i, r in enumerate(top, start=1):
        prev_pos = prev_week_positions.get(r["canco_id"])
        canvi = (prev_pos - i) if prev_pos is not None else None
        results.append(
            {
                "canco_id": r["canco_id"],
                "score_setmanal": round(r["final_score"], 2),
                "posicio": i,
                "posicio_anterior": prev_pos,
                "canvi_posicio": canvi,
                "weekly_plays": r["weekly_plays"],
                "weekly_plays_eff": r.get("weekly_plays_eff", r["weekly_plays"]),
                "age_factor": r["age_factor"],
                "past_top_factor": r["past_top_factor"],
                "monopoli_factor": r["monopoli_factor"],
            }
        )
    return results


# ── Factors ───────────────────────────────────────────────────────────


def _age_factor(data_llancament: date | None, today: date, exponent: float) -> float:
    """1 - min(1, (dies/365)^exponent). Newer = closer to 1, older → 0."""
    if data_llancament is None:
        return 1.0
    days = max((today - data_llancament).days, 0)
    penalty = min(1.0, (days / 365.0) ** exponent)
    return max(0.0, 1.0 - penalty)


def _past_top_factor(prior_positions: list[int], coef_base: float) -> float:
    """Multiplicative factor for prior weeks at top.

    Each past position N contributes `coef_base / 2^(N-1)` to a cumulative
    penalty. Factor = max(0, 1 - total_penalty).
    """
    if not prior_positions:
        return 1.0
    total = 0.0
    for pos in prior_positions:
        if pos < 1:
            continue
        total += coef_base / (2.0 ** (pos - 1))
    return max(0.0, 1.0 - total)


def _soft_cap_knee(
    territori: str, cfg: ConfiguracioGlobal, today: date
) -> float | None:
    """Adaptive plays knee for `territori`, or None when the cap is off.

    K = max(floor, multiplicador × median(top-N weekly_plays, last W weeks)).
    The median is read from stored TopSetmanal rows (positions ≤ N over the
    trailing window) so it costs one cheap query and never re-derives the
    signal. With no usable history the median is empty and we fall back to
    the floor (and to None when the floor is 0, i.e. no compression).
    """
    if not cfg.soft_cap_actiu:
        return None
    floor = float(cfg.soft_cap_floor_escoltes or 0)
    multiplicador = float(cfg.soft_cap_multiplicador or 0)
    top_n = int(cfg.soft_cap_base_top_n or _SOFT_CAP_TOP_N)
    window_start = today - timedelta(weeks=_SOFT_CAP_WINDOW_WEEKS)
    plays = list(
        TopSetmanal.objects.filter(
            territori=territori,
            setmana__gte=window_start,
            # …and strictly BEFORE the week being computed: see
            # `_setmana_en_curs`. Reading our own just-saved rows made the
            # knee move under us mid-run.
            setmana__lt=_setmana_en_curs(today),
            posicio__lte=top_n,
            weekly_plays__isnull=False,
        ).values_list("weekly_plays", flat=True)
    )
    if not plays:
        return floor if floor > 0 else None
    knee = max(floor, multiplicador * float(median(plays)))
    return knee if knee > 0 else None


def _apply_soft_cap(plays: float, knee: float | None) -> float:
    """Compress `plays` above `knee` logarithmically; leave it intact below.

    plays_eff = knee · (1 + ln(plays / knee))   for plays > knee > 0
    Monotone, so ordering among the compressed outliers is preserved; the
    whole normal range (plays ≤ knee) is returned unchanged.
    """
    if knee is None or knee <= 0 or plays <= knee:
        return plays
    return knee * (1.0 + math.log(plays / knee))


# ── PPCC aggregation ──────────────────────────────────────────────────


def _calcular_top_ppcc(
    resultats_previs: dict[str, list[dict]] | None = None,
) -> list[dict]:
    """Aggregate all non-PPCC rankings, penalise by source position, dedupe.

    The per-position penalty (`ppcc_penalitzacio_per_posicio`, default
    0.04) lives on `ConfiguracioGlobal` since 2026-04-25 (Sprint A);
    editing it from staff config now reaches the ranking without code.

    PPCC **aggregates, it does not compute** (CLAUDE.md §6). `calcular_top`
    passes the territorial results it has just produced via
    `resultats_previs`, so the global top is a re-scoring of exactly the
    numbers we published per territori. Recomputing them here instead is
    what let the two disagree on 2026-08-15: the command saves each
    territori before this runs, and the second pass read those fresh rows
    (see `_setmana_en_curs`). The recompute stays as the fallback for a
    standalone `--territori PPCC`, where nothing has been computed yet.
    """
    cfg = ConfiguracioGlobal.load()
    pos_penalty = float(cfg.ppcc_penalitzacio_per_posicio)
    source_territoris = [t for t in territoris_amb_top_propi() if t != "PPCC"]
    all_results: list[dict] = []
    for t in source_territoris:
        previs = (resultats_previs or {}).get(t)
        for r in previs if previs is not None else calcular_top_territori(t):
            r = dict(r)
            r["territori_original"] = t
            all_results.append(r)

    if not all_results:
        return []

    for r in all_results:
        pos = r.get("posicio", 1)
        score = float(r.get("score_setmanal") or 0.0)
        r["score_global"] = round(score * (1.0 - (pos - 1) * pos_penalty), 4)

    best_by_canco: dict[int, dict] = {}
    for r in all_results:
        cid = r["canco_id"]
        if (
            cid not in best_by_canco
            or r["score_global"] > best_by_canco[cid]["score_global"]
        ):
            best_by_canco[cid] = r

    deduped = sorted(best_by_canco.values(), key=lambda x: -x["score_global"])
    out: list[dict] = []
    for i, r in enumerate(deduped[:100], start=1):
        out.append(
            {
                "canco_id": r["canco_id"],
                "score_setmanal": r["score_global"],
                "posicio": i,
                "posicio_anterior": r.get("posicio_anterior"),
                "canvi_posicio": r.get("canvi_posicio"),
                "weekly_plays": r.get("weekly_plays"),
                "weekly_plays_eff": r.get("weekly_plays_eff", r.get("weekly_plays")),
                "age_factor": r.get("age_factor"),
                "past_top_factor": r.get("past_top_factor"),
                "monopoli_factor": r.get("monopoli_factor"),
            }
        )
    return out


# Historical: keep Decimal imported so tests that inspect module-level
# names don't regress; not used in live code but signals the v2.0 sweep
# touched this module.
_ = Decimal
