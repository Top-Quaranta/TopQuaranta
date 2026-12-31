# ranking — invariants

<!-- Algorithm v2.0 (`ranking/algorisme.py`), the signal table
     `SenyalYouTube`, the two outputs (`TopSetmanal`
     official, `TopProvisional` rolling), the `ConfiguracioGlobal`
     singleton and the three distribution gates. Formulas below are the
     contract; coefficients live in `ConfiguracioGlobal` — read the
     config, not this doc, for current values. -->

## Invariants

### Score
- **`base = plays_eff × age × past_top`; `final = base × monopoli`; rows
  with `final < 1` dropped; top 100 kept, ≤40 published.**
  `age = max(0, 1 − min(1, (days/365)^exp))`;
  `past_top = max(0, 1 − Σ coef/2^(pos−1))` over prior `TopSetmanal`
  rows of the *same territori* at pos ≤ 40; `monopoli = (1−p_album)^n ×
  (1−p_artista)^n` over rows already ranked above in this pass. Guarded by:
  `ranking/tests/test_coherencia_ranking.py` (age, past-top, monopoly, ordering).
- **A `TopSetmanal` row means "was in the top 40". Positions 41-100 live
  in `TopPortes`, written in the same transaction, and nothing public
  reads them.** Why: every reader of the archive (past-top, year pages,
  social) would otherwise need a `posicio <= 40` it does not have.
  Guarded by: `ranking/tests/test_portes_i_index.py`.
- **`IndexSetmanal` is recomputed whole (`calcular_index`, daily) with
  the ranking's own `visualitzacions_setmanals`, read on the Saturday.**
  `visualitzacions` is NULL, never 0, for a week with no comparable
  snapshots, and never a partial sum for one whose base predates the
  per-video detail (2026-08-19); always read it next to
  `cancons_mesurades`, because the sum also grows when we match more
  videos. By month (`index.per_mesos`, `/api/v1/staff/index/`) a week
  belongs to the month of its Saturday, and the month's total is NULL
  unless every Saturday of it is stored with a total. Guarded by:
  `ranking/tests/test_portes_i_index.py`.
- **Every `TopSetmanal` read excludes the week being computed**
  (`_setmana_en_curs`, `setmana__lt`): past-top penalty, `canvi_posicio`,
  soft-cap median. Why: otherwise a re-run reads the rows it just saved
  and penalises #1 more than #2 (Bocc/Rosalía inversion, 2026-08-15).
  Guarded by: `test_coherencia_ranking.py::test_recalculating_the_same_week_is_idempotent`.
- **Eligibility floor `min_escoltes_top` is judged on raw plays; the
  soft cap only reshapes score.** Soft cap (`soft_cap_actiu`, off by
  default): `plays_eff = K(1+ln(plays/K))` above knee
  `K = max(floor, mult × median(top-N weekly_plays, last 10 weeks))`,
  per territori, before PPCC aggregation. Guarded by:
  `ranking/tests/test_soft_cap.py`.
- **Candidate pool = `Canco.objects.public()` within `DIES_CADUCITAT`
  whose main artist OR any collaborator sits in the territori.** No
  `artista.aprovat` check. Guarded by:
  `ranking/tests/test_algorisme_collaboradors.py`.

### Signal: weekly YouTube views (`ranking/senyal_youtube.py`)
- **`weekly_plays` is this week's YouTube views and nothing else; the
  floor is `min_senyal_combinat`, in views.** Last.fm was the first
  signal and was retired on 2026-12-03 (ADR-0018). Its table
  (`SenyalDiari`) and the knobs that weighed plays against views
  (`min_escoltes_top`, `youtube_pes_escolta`, `youtube_dies_minims`) are
  gone; every reading that produced the April–November 2026 tops is
  archived in `/home/topquaranta/archive/senyaldiari-lastfm-2026.csv.gz`, and old
  `config_snapshot`s still carry the three values. Guarded by:
  `ranking/tests/test_youtube_al_top.py::test_a_week_of_views_charts_and_more_views_rank_higher`.
- **An Art Track published less than 7 days ago counts its whole
  counter from the first reading, never rescaled; every other video
  needs a base snapshot 4–10 days old** (`MARGE_DIES`). Why: all a
  three-day-old video has, it earned this week — a fact, where the old
  Last.fm "fresh release" branch was a guess that kept banking
  re-issues' lifetime counts. The evidence is the video's own
  publication date (`Canco.youtube_publicat_at`); only the Art Track
  lane carries one, so an own-channel clip attached this week still
  brings nothing. Guarded by:
  `test_youtube_al_top.py::test_an_art_track_born_this_week_counts_from_its_first_reading`,
  `::test_an_old_video_with_a_single_reading_still_waits`,
  `::test_a_fresh_art_track_is_counted_once_and_never_rescaled`,
  `::test_only_the_art_track_is_trusted_to_be_new`.
- **Weekly views = Σ per-video deltas over videos present in both
  snapshots.** A lane contributes from the day after it appears; a lane
  that vanishes subtracts nothing; a song without a comparable pair is
  *absent*, not zero. Why: `views` is a sum of lanes and a new lane brings
  its lifetime count (Andreu Valor: 103 048 false vs 17 real). Guarded by:
  `test_youtube_al_top.py::test_a_lane_that_appeared_this_week_does_not_count_as_views`,
  `::test_swapping_a_video_does_not_count_either`,
  `analytics/tests/test_informe_yt_comparativa.py`.

### PPCC and territories
- **PPCC aggregates the results it is handed, it does not recompute.**
  `score_global = score × (1 − (pos−1)×p)`, dedup by canço keeping max,
  top 100; PPCC has no permanence penalty of its own (never read as
  history). Only a standalone `--territori PPCC` recomputes. Guarded by:
  `test_coherencia_ranking.py::test_ppcc_aggregates_the_results_it_is_given`.
- **Fixed CAT/VAL/BAL + aggregates ALT/PPCC always run; an optional
  territori gets its own top iff it has ≥ `min_cancons_ranking_propi`
  eligible songs, otherwise it folds into ALT** (`territoris_amb_top_propi`).
  Untested.
- **`calcular_top`: `--setmana` must be a Monday; non-aggregates first,
  aggregates last; each territori is delete + bulk_create in one
  transaction; provisional truncates and rebuilds.** Guarded by:
  `ranking/tests/test_calcular_ranking.py` (partial).
- **Each `TopSetmanal` row carries `algorithm_version` + `config_snapshot`,
  and the snapshot holds EVERY `ConfiguracioGlobal` field the algorithm
  reads** (`calcular_top::_CONFIG_SNAPSHOT_FIELDS`) — including
  `youtube_pes_escolta` and `min_senyal_combinat`, which decide what unit
  `weekly_plays` is even in. Guarded by:
  `test_calcular_ranking.py::test_el_snapshot_recull_tot_el_que_llig_l_algorisme`,
  which reads `algorisme.py` rather than pinning a list.

### Config and gates
- **`ConfiguracioGlobal` is a singleton (`pk=1`, `full_clean()` on every
  save; `load()`).** Guarded by: `ranking/tests/test_models.py::TestConfiguracioGlobal`.
- **The staff config endpoint masks any field whose name contains
  `_token|_secret|_password|_key|_apikey`** and hides the distribution
  section entirely (`web/api/staff/configuracio.py::_SECRET_PATTERNS`).
  Latent — no field matches today; masking itself untested.
- **Three distribution gates, in order: `distribucio_activa` (master) →
  per-channel `*_actiu` → `MatriuPublicacio.actiu_per(canal, tipus)`
  (fail-open when no row).** `pot_publicar(canal)` = first two;
  `pot_publicar_tipus` = all three; web and RSS are never matrix-gated.
  Guarded by: `ranking/tests/test_models.py::TestPotPublicar`,
  `social/tests/test_matriu_distribucio.py`.

## Traps
- `MAX_POSICIONS_TOP` exists in `music/constants.py` but `algorisme.py`
  (`posicio__lte=40`) and `calcular_top.py` (`<= 40`) hardcode 40.
- `TopSetmanal.algorithm_version` model default is `"v1.0"`; only
  `calcular_top` writes `"v2.0"`. Rows created elsewhere lie.
- `test_soft_cap.py::TestMergeInertness` is a docstring with no tests.
- `MatriuPublicacio.dia_setmana` / `pot_distribuir_avui` are gone
  (migration `ranking 0025`); publish days come from `social.calendari`.

## Where the detail lives
- code: `ranking/algorisme.py`, `ranking/senyal_youtube.py`,
  `ranking/models.py`, `ranking/management/commands/calcular_top.py`
- archived narrative: `docs/archive/architecture/algorithm.md`
- ADRs: none specific; YouTube rationale in `docs/architecture/analytics-youtube.md`
