# ranking — invariants

<!-- Algorithm v2.0 (`ranking/algorisme.py`), the signal table
     `SenyalYouTube` (and `SenyalDiari`, Last.fm, frozen at 2026-12-01), the two outputs (`TopSetmanal`
     official, `TopProvisional` rolling), the `ConfiguracioGlobal`
     singleton and the three distribution gates. Formulas below are the
     contract; coefficients live in `ConfiguracioGlobal` — read the
     config, not this doc, for current values. -->

## Invariants

### Last.fm weekly plays (`_compute_weekly_plays`) — RETIRED path
- **Last.fm is retired for good (2026-12-03, ADR-0018): from 2026-12-05 this
  section contributes 0 to every song** (see the self-off rule at its
  end). It describes code still in the repo until removed; the live
  signal is §YouTube below. Do not tune or extend it.
- **`weekly_plays = playcount_today − playcount_≈7d`; the delta is never
  extrapolated from a shorter baseline.** Baseline = closest row within
  ±`_WEEK_WINDOW_DAYS` (3) of −7 d, else any row ≥4 d old rescaled ×7/gap;
  no baseline → 0 (song out). Negative → 0. Guarded by:
  `ranking/tests/test_compute_weekly_plays.py`.
- **A release <7 d old counts its whole counter — unless the same artist
  already has an older track with the same `_track_identity`** (a
  re-issue: Last.fm returns the original's lifetime count). Looked up over
  the artist's *whole* catalogue, not the pool. Guarded by:
  `test_compute_weekly_plays.py::test_reissue_of_an_older_homonym_is_not_fresh`,
  `test_coherencia_ranking.py::test_reissue_does_not_bank_the_originals_lifetime_playcount`.
- **…and unless the Art Track was published >180 d before that release
  date** (`Canco.youtube_publicat_at`): the distributor generates it on
  release day, so it dates the *recording* while our date may be a
  re-edition's. Direct evidence where the homonym rule needs a guess,
  and it covers 73 % of the live catalogue. The margin sits in the gap,
  not next to the noise: in a 500-song sample (2026-08-22) 93,4 % of Art
  Tracks fall within ±30 d of our date, none between 61 and 180 d, and
  the 2 % beyond a year were remasters and re-issues. Guarded by:
  `test_compute_weekly_plays.py::test_un_art_track_molt_anterior_desmenteix_la_data_de_llancament`.
- **…and unless the counter has barely moved across the readings we
  have** (growth between first and last reading < 5 % of the counter,
  `_CREIXEMENT_MINIM_ESTRENA`). A premiere accrues day by day; a
  re-issue's lifetime counter sits still, so ≥2 readings of nearly the
  same number are not a week of listening whatever the release date
  says. Not "identical": Lax'n'Busto's 1991 live single read 10.952 →
  10.953 and was #1 CAT/Global on 2026-11-14. Production sample: re-issues
  grow 0–0.3 %, real premieres ≥ 10 % in a day. One reading alone is no evidence and
  the premiere stands. This reads directly the fact the two guards above
  infer, so it also catches a re-issue whose original we do not hold and
  one with no Art Track (Cucorba, 2026-09-24: 13 re-issued 1980s
  children's songs, flat counters, 5 in BAL's top-40 at #1/#4/#9/#25/#40
  on zero listening). Guarded by:
  `test_compute_weekly_plays.py::test_un_comptador_parat_no_es_una_estrena`.
- **…and unless the ISRC's own year is more than two years older than
  the release** (`_any_isrc`, `_MARGE_ANYS_ISRC`). It is the only guard that
  works on the first reading: the counter guard needs two, and a re-issue
  ingested the day before the top has one. Guarded by:
  `test_compute_weekly_plays.py::test_un_isrc_antic_no_es_una_estrena_ni_amb_una_sola_lectura`.
- **Last.fm merge steps are excised** (`_robust_weekly_from_series`): a
  one-day jump that is ≥8× the song's median daily rate AND ≥40 % of the
  cumulative AND ≥300 absolute is dropped and the week refilled from the
  other days. Strict 7-day window, so the week after a merge is untouched.
  Guarded by: `test_compute_weekly_plays.py::test_robust_series_*`, `::test_calib_*`.
- **A baseline is only valid against the same recording**
  (`lastfm_returned_track` normalised); a track switch falls to 0 until a
  new baseline accrues. Guarded by: `test_compute_weekly_plays.py::test_track_switch_*`.
- **`SenyalDiari` rows with `error=True` or `corregit=True` never enter
  the pool.** `corregit` is set by `detectar_anomalies_senyal` (06:45,
  |Δ| ≥ 100 AND > 20× median |Δ| → flag, never delete) and by
  `obtenir_senyal` drift detection. Guarded (writer side) by:
  `ingesta/tests/test_detectar_anomalies_senyal.py`; reader side untested.

- **Last.fm contributes nothing when the territori's pool has no valid
  reading in the last `_LASTFM_DIES_VIU` (3) days** — no `SenyalDiari`
  row enters the calculation and the top runs on YouTube alone. Why: the
  rolling delta keeps finding "the latest reading" of a dead source and
  rescales it to a week (the 2026-12-12 top would have been one day's
  delta ×7). This rule is what keeps the frozen table out of the score;
  it must survive until the Last.fm path is deleted. Guarded by:
  `test_youtube_al_top.py::test_un_last_fm_parat_no_s_extrapola`,
  `::test_un_forat_curt_de_last_fm_no_l_apaga`.

### Score
- **`base = plays_eff × age × past_top`; `final = base × monopoli`; rows
  with `final < 1` dropped; top 100 kept, ≤40 published.**
  `age = max(0, 1 − min(1, (days/365)^exp))`;
  `past_top = max(0, 1 − Σ coef/2^(pos−1))` over prior `TopSetmanal`
  rows of the *same territori* at pos ≤ 40; `monopoli = (1−p_album)^n ×
  (1−p_artista)^n` over rows already ranked above in this pass. Guarded by:
  `ranking/tests/test_coherencia_ranking.py` (age, past-top, monopoly, ordering).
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

### YouTube — the signal (`ranking/senyal_youtube.py`)
- **Since 2026-12-05 `plays` is always 0 and `signal = weekly_views`.**
  The `plays × youtube_pes_escolta` term and the wording "second source"
  below date from when Last.fm was alive.
- **There is no switch.** It activates when ≥ `youtube_dies_minims` (7)
  days of *per-video* history exist (`actiu`); rows without
  `views_per_video` do not age the history. Then `signal = plays ×
  youtube_pes_escolta + weekly_views` and the floor becomes
  `min_senyal_combinat`. Multiply plays, never divide views (an absolute
  floor would drop YouTube-only songs). Guarded by:
  `ranking/tests/test_youtube_al_top.py`.
- **The combined floor is deliberately low, and that is editorial, not an
  oversight.** `min_senyal_combinat` (200) at weight 1000 is also "a
  fifth of one play": with YouTube on, a song with a single scrobble and
  zero views charts. Last.fm penetration among Catalan-music listeners is
  tiny, so one play is real signal; a short chart is worse than a chart
  with a modest tail. Do not "fix" this by raising the floor to play
  units. Guarded by:
  `test_youtube_al_top.py::test_una_sola_escolta_basta_quan_youtube_compta`.
- **Weekly views = Σ per-video deltas over videos present in both
  snapshots.** A lane contributes from the day after it appears; a lane
  that vanishes subtracts nothing; a song without a comparable pair is
  *absent*, not zero. Why: `views` is a sum of lanes and a new lane brings
  its lifetime count (Andreu Valor: 103 048 false vs 17 real). Guarded by:
  `test_youtube_al_top.py::test_a_lane_that_appeared_this_week_does_not_count_as_views`,
  `::test_swapping_a_video_does_not_count_either`,
  `analytics/tests/test_informe_yt_comparativa.py`.
- **`SenyalYouTube` is a separate table from `SenyalDiari`** — a view is
  not a scrobble; combining is editorial and happens only in the algorithm.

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
- Old docs promised YouTube stays out of the score "until decided" — the
  self-activation above supersedes that (2026-08-19).

## Where the detail lives
- code: `ranking/algorisme.py`, `ranking/senyal_youtube.py`,
  `ranking/models.py`, `ranking/management/commands/calcular_top.py`,
  `ingesta/management/commands/{detectar_anomalies_senyal,arxivar_senyal_vell}.py`
- archived narrative: `docs/archive/architecture/algorithm.md`
- ADRs: none specific; YouTube rationale in `docs/architecture/analytics-youtube.md`
