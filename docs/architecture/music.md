# music — invariants

<!-- Domain models (Artista / Album / Canco / Territori / Municipi),
     external-identity tables (ArtistaDeezer, ArtistaLastfmSimilar,
     MB + YouTube fields), the two audit trails and the RF classifier.
     Fields/indexes: `music/models.py`. "Untested" = rule in code, no
     test would fail if broken — the first place to add one. -->

## Invariants

### Artista identity and state
- **`aprovat` and `pendent_review` are never both True.** Three states:
  live / in queue / tombstoned. Guarded by: `CheckConstraint
  artista_no_aprovat_pendent_review` (`music/models.py`). Untested.
- **`auto_descobert` is immutable provenance, not queue membership**
  (migration `music 0042` split the two; no service writes it).
- **`aprovat=True ⇒ ≥1 external anchor` (an `ArtistaDeezer` row OR a
  `musicbrainz_id`).** Losing the last Deezer id de-approves only when the
  MBID is also missing (`music/signals.py::unapprove_on_last_deezer_removed`,
  post_delete, writes via `.update()` so nothing refires). Approval
  *paths* are stricter: staff cannot approve without a Deezer anchor,
  and a Deezer id owned by another artist is a 409 (`web/tests/
  test_deezer_gate.py`). The MBID-keeps-approved branch is untested.
- **`aprovat=True ⇒ ≥1 ArtistaLocalitat`.** `Artista.clean()` — only
  runs via `full_clean()`, never from `save()`; approve endpoints call
  it. Untested.
- **`Artista.territoris` is derived, never edited.** Recomputed (on
  commit, once per transaction) from `ArtistaLocalitat → Municipi →
  Territori`; a `localitat_manual` (municipi NULL) adds `ALT` even when
  PPCC localitats exist; zero localitats keeps the legacy M2M. Guarded
  by: `music/signals.py::sync_territoris_on_localitat_{save,delete}`,
  `Artista.sync_territoris_from_localitats`. Untested.
- **Discarded pendents are tombstoned, not deleted** (`aprovat=False,
  pendent_review=False`, row kept; hidden from staff lists). Why: the
  Last.fm-similars resolver matches the surviving row and never re-queues
  it — deleting made the same name resurrect 4× (audit 2026-06-02).
  Guarded by: `web/tests/test_pendent_descartar.py`.
- **Homonym auto-unlink.** When every track of an artist is rejected
  `desvincular_artista` and none stays active, all `ArtistaDeezer` rows
  go and the artist lands on `pendent_review=True` — MBID does not exempt
  (new releases come from Deezer). Mixed motius → human review. Guarded
  by: `music/tests/test_homonym_unlink.py`.
- **`nom_normalitzat`** (`normalitza_nom_homonim`: NFKD, lowercase,
  `[a-z0-9]` only) is rewritten on every `Artista.save()` and is the one
  homonym key (YouTube channel matching reuses it). Guarded by:
  `music/tests/test_homonims.py`.
- **`musicbrainz_id` / `spotify_id` `"" → NULL` in `save()`** (Artista,
  Album, Canco). Why: two empty strings collide in a UNIQUE column.
  Guarded by: `music/tests/test_save_normalization.py`.
- **D5: an artist is never a collaborator on its own track**
  (`m2m_changed` raises `ValidationError`); ingest compares against
  *all* of an artist's Deezer ids, not only the principal. Guarded by:
  `music/signals.py::prevent_self_collab`,
  `music/tests/test_services.py::TestProcessarCollaboradorsPendents::test_skips_self_collab`.
- **`Artista.save` strips the query string and fragment from
  `instagram_url`.** Why: links copied from the app carry tracking
  parameters, and with them `instagram_username` reads no handle, so the
  artist is silently never tagged, mentioned or matched (three artists,
  2026-12-25). Guarded by:
  `music/tests/test_models.py::test_instagram_url_loses_tracking_parameters_so_the_handle_is_readable`.

### Canço
- **One `Canco` row per recording; territory is derived** as
  `artista.territoris ∪ artistes_col.territoris` (`Canco.get_territoris`).
  Guarded by: `music/tests/test_models.py::TestCanco`.
- **ISRC unique when set** — `UniqueConstraint canco_isrc_unique_when_set`
  (partial, `isrc != ""`). Ingest catches the `IntegrityError` and skips
  (see `ingesta.md`). Constraint itself untested.
- **Public = `verificada=True AND activa=True`; pendent = `verificada=False
  AND activa=True`.** Always `Canco.objects.public()` / `.pendents()`.
  Guarded by: `music/tests/test_canco_public_manager.py` (`pendents()`
  untested); `ArtistaQuerySet` siblings in `music/tests/test_artista_queryset.py`.
- **A pendent canço is reviewable only if it has ≥1 approved artist**
  (main or collaborator). Orphans are deactivated (`activa=False`), never
  deleted; rows with non-empty `contributors_raw` are spared. Predicate
  `music.services.has_approved_artist`, bulk `orphan_pendents_qs`; applied
  by `rebutjar_artista` and weekly `netejar_cancons_orfes --grace-days 7`.
  Guarded by: `music/tests/test_services.py::TestOrphanPendents`,
  `music/tests/test_netejar_cancons_orfes.py`.

### Last.fm leftovers (frozen data, ADR-0018)
- **What remains of Last.fm on `Artista` is read-only data nothing
  refreshes: `lastfm_bio_*` and `lastfm_image_*` (public bio / image
  fallback), `lastfm_tags` (genre inference, newsletter brief),
  `lastfm_auto_match_disabled` (set when staff cleared a homonym's data;
  genre inference then ignores the tags) and `ArtistaLastfmSimilar` /
  `nb_similars_lastfm` (order of the pending queue, "similar artists" on
  SEO pages).** The alias table, `lastfm_nom`, the listener / playcount
  stats and `SenyalDiari` were dropped on 2026-12-03; copies in
  `/home/topquaranta/backups/lastfm-retirat-20261203/`.

### MusicBrainz
- **Auto-match is name + PPCC location, never Lucene score**
  (`MB_AUTO_MATCH_SCORE=50` is only a floor). No localitats → refuse;
  candidate without `area` → refuse; >1 PPCC match → refuse;
  `mb_blocked_mbids` skipped; `mb_auto_match_disabled` kills it.
  Guarded by: `music/tests/test_mb_resolve_location.py`.
- **`validate_artista_area` treats "Spain"/"France" as inconclusive** —
  only an explicit non-PPCC country auto-unassigns (+ blocklist + audit
  `artista_mbid_auto_unassign`). Guarded by:
  `test_mb_resolve_location.py::test_validate_treats_spain_as_inconclusive`.
- **Changing an MBID resets the artist's Album/Canço MB fingerprints**
  (`sync_from_mbid`, also on staff PATCH), so a wrong MBID leaves no residue.

### Audit trails
- **`HistorialRevisio` is append-only by convention** (no constraint;
  the one mutable field is `reconsiderada`). It snapshots track/artist/
  ML state at decision time and is the RF training set. `motiu` ∈
  `MOTIUS_REBUIG` (action codes) | `ok` | `auto_ml` | `auto_whisper`.
  Sole writer `music/verificacio.py::crear_historial`. A rejected
  `(isrc, deezer_id)` blocks re-ingest until `reconsiderada=True`
  (`ingesta/tests/test_previously_rejected_reconsiderada.py`).
- **`StaffAuditLog` snapshots `target_type/id/label` and never raises**
  (`music/audit.py::log_staff_action` returns `None` on failure) — an
  audit outage cannot 500 a staff action.
- **`Album.anunciat_at` records that a novetats publication carried the
  release; NULL means never announced.** Written only by
  `social.payload.marca_anunciats` from the publish sites (any channel),
  first-write-wins; a preview never stamps. It exists because the only
  previous answer to "did we announce this?" was arithmetic on
  publication dates, and that arithmetic silently lost 41 of 136
  releases between July and September 2026. Read by the novetats window
  and by the sonda's priority. Guarded by:
  `social/tests/test_novetats_finestra.py::TestAnunciatAt`.

### ML classifier (`music/ml.py`)
- **`FEATURE_NAMES` is append-only.** `_get_clf` flags a model whose
  `n_features_in_ ≠ len(FEATURE_NAMES)` as `MISALIGNED` (ERROR log,
  heuristic fallback); `entrenar_model` refuses while the deploy lock
  exists. Guarded by: `music/tests/test_ml_load_validation.py`,
  `music/tests/test_ml_spotify_dispersion.py` (index pin).
- **An unreadable model degrades, it does not crash.** A dependency bump
  can make the joblib unloadable; `_get_clf` then flags it like a
  misalignment and returns `None` (heuristic). `tq-deploy` checks the
  model loads cleanly on the new venv and otherwise launches
  `recalcular_ml --entrenar sempre` detached. Guarded by:
  `test_ml_load_validation.py::test_get_clf_degrades_to_heuristic_when_the_pickle_is_unreadable`.
- **Training and bulk rescoring happen ONLY in the `recalcular_ml` cron**
  (nightly 05:45, `SingletonLock("recalcular_ml")`, exit 75 on contention);
  no web request may start them. Until 2026-09 a daemon thread inside the
  gunicorn worker did it every 5 staff decisions: it died unnoticed, so the
  last completed run was 13-09 while 15 % of pendents carried a stale
  `ml_confianca` — the key the staff queue sorts by. Scope is `pendents()`,
  not every `verificada=False` row. Guarded by:
  `music/tests/test_ml_recalc_cron.py`.
- **`auto_ml` decisions never feed training; `auto_whisper` ones do**
  (`entrenar_model` excludes only `MOTIU_AUTO_ML`; Whisper is an
  independent oracle). Guarded by:
  `music/tests/test_ml_auto_decide.py::test_auto_ml_decisions_excluded_from_training`
  (inclusion side untested).
- **No ML sub-tier auto-decides on its own** (`ML_AUTO_*_SUBTIERS = ()`); the
  only auto-approval is Whisper `p_ca > WHISPER_AUTO_APPROVE_P_CA` (0.90,
  strict, from `whisper_all_probs["ca"]`) with an approved artist anchor.
  Guarded by: `test_ml_auto_decide.py::test_no_subtier_is_currently_auto`,
  `music/tests/test_services.py::TestAutoAprovarPerWhisper`.
- **The language rejection needs two voters**
  (2026-12-26): class C **and** Whisper's top language ≠ `ca` at or
  above that language's bar (`WHISPER_AUTO_REJECT_P`: English 0.90,
  every other language 0.80 — English is where Whisper mishears
  Catalan most), on a pending track with an approved artist. Either signal alone, or no Whisper output,
  leaves it for staff. Motiu `auto_altra_llengua`; these rows are out of
  RF training (`MOTIUS_FORA_ENTRENAMENT`) because the RF is one of the
  voters, and each can be undone from `/staff/rebutjos-automatics`
  (unblocks, restores and approves). Guarded by:
  `music/tests/test_auto_rebuig_altra_llengua.py`.
- **The homonym rejection runs on staff's own evidence** (2026-12-31):
  a pending track is rejected alone (`auto_altre_artista`) when its
  Deezer profile has approved songs of one Spotify artist and
  `ALTRE_ARTISTA_MIN_REBUTJOS` (3) hand rejections, none approved or
  reconsidered, of the track's Spotify artist. Never without another
  approved Spotify artist on the profile (an artist who mostly sings in
  another language keeps their own), never when ours is among the
  track's artists, and automatic rejections are not evidence. Same undo
  page. Guarded by: `music/tests/test_auto_rebuig_altre_artista.py`.
- **Rejection ratios are Bayesian-smoothed** (`RATIO_PRIOR_K=5, P=0.5`);
  the pair key is `(artista_deezer_id, artista_spotify_id)` with fallbacks.
  Guarded by: `music/tests/test_ml_pair_rejection_ratio.py`.

### Ops primitives
- **`music.locks.SingletonLock` exits 75 on contention** (`tq-run` →
  `SKIPPED_BY_LOCK`, `last_run` not refreshed); `"ram_heavy"` is shared
  by `analitzar_whisper` and `obtenir_metadata_musicbrainz` (CX22 OOM).
  Untested; the shared name is not pinned anywhere.
- **`music.dates.project_week_number`: Sat 2026-04-25 = week 34;
  weeks start Saturday.** ~10 consumers, no dedicated test.

## Traps
- `youtube_channel_id` (auto "- Topic" channel) ≠ `youtube_url` /
  `youtube_canal_oficial` (the band's human channel). Mixing them
  double-counts the Art Track. `youtube_canal_revisat`,
  `Canco.youtube_revisat` and `instagram_revisat` mean "reviewed, has
  none" — a final state, and what makes the daily work queues drain.
- `Canco.youtube_publicat_at` is the Art Track's publication date and
  means *when the recording appeared*, not when we matched it
  (`youtube_matched_at`). The ranking reads it as age evidence; write it
  only from the Art Track lane.
- `instagram_suggerit` is a candidate, not evidence; `instagram_rebutjat_at`
  (Meta code 110) blanks the public URL. Never promote a suggestion by code.
- `Album.descartat=True` is the only permanent exclusion from ingest;
  `last_album_check` is a cooldown, not a done-flag.
- `TERRITORIS_VALIDS` (ranking-eligible) ≠ the 10 `Territori` rows.

## Where the detail lives
- code: `music/models.py`, `music/signals.py`, `music/services.py`,
  `music/verificacio.py`, `music/ml.py`, `music/constants.py`,
  `music/locks.py`, `music/dates.py`, `music/audit.py`
- archived narrative: `docs/archive/architecture/models.md`
- ADRs: 0004 (workflow sol·licituds / `reconsiderada`), 0014 (Whisper LID)
