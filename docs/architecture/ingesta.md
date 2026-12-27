# ingesta — invariants

<!-- Every management command that talks to an external API (Deezer,
     MusicBrainz, Spotify, YouTube, Viasona; Last.fm is retired) plus the API
     clients, the caducitat helper and the self-hosted cover pipeline.
     Schedule: `deploy/cron.topquaranta` (+ `deploy/cron-meta.json` for
     thresholds). Command flags: `--help`. "Untested" = rule in code,
     no test would fail if broken. -->

## Invariants

### Cross-cutting
- **Clients never raise on transport/API failure — they return `None`
  / empty**, retry `MAX_API_RETRIES` (3) with backoff and honour
  `DEEZER_RATE_LIMIT` (1 s) / MB 1 req/s.
  Guarded by: `ingesta/tests/test_deezer_client.py`.
- **A run whose per-item failure rate exceeds 50 % must exit non-zero**
  (`CommandError` at the end; per-item fail-open stays). Why: a dead
  upstream otherwise reports `status=OK` forever. Guarded by:
  `ingesta/tests/test_exception_threshold.py`.
- **Single-instance commands use `SingletonLock` → exit 75 → `tq-run`
  writes `SKIPPED_BY_LOCK` without refreshing `last_run`; `tq-health`
  escalates after `skip_concern` skips** (`deploy/cron-meta.json`).
  Commands may print `WORK_DONE=<n>` (last occurrence wins).
- **Deezer quota code 4 latches a process-wide flag; no further Deezer
  call is made that run** (`deezer.quota_exhausted()`). Guarded by:
  `ingesta/tests/test_deezer_quota.py`.
- **Titles are stored with Deezer casing verbatim; only
  `normalize_apostrophes` runs.** No titlecase at ingest. Guarded by:
  `test_obtenir_metadata.py::test_titles_stored_raw_apostrophes_normalized`.
- **A rejected `(isrc | deezer_id)` is never re-created by any ingest
  path unless `HistorialRevisio.reconsiderada=True`** (`_previously_rejected`
  in `obtenir_novetats` and `obtenir_metadata`). Guarded by:
  `ingesta/tests/test_previously_rejected_reconsiderada.py`.
- **Caducitat has one definition** — `ingesta/caducitat.py::
  caducitat_cutoff()` = today − `DIES_CADUCITAT`; `is_caducat` /
  `exclude_caducats` use `__lt`, so NULL-dated rows are **kept**.
  `netejar_caducades` (04:00) deletes only `verificada=False, activa=True`
  past it (`activa=False` rejections stay forever as dedup markers);
  no ingest path creates a caducat canço; `enriquir_spotify`'s pending
  pool must equal the purge's survivors. Guarded by:
  `ingesta/tests/test_caducitat_guard.py`, `test_netejar_caducades.py`,
  `test_enriquir_spotify.py::test_caducat_pending_never_selected`.

### Deezer catalogue (`obtenir_novetats` hourly, `obtenir_metadata` on demand)
- **Every non-`descartat` album with a `deezer_id` is re-checked on a
  per-album cooldown keyed on `Album.last_album_check`** (<30 d since
  release → 24 h, 30–365 d → 7 d, else 30 d; NULL first). `descartat` is
  the only permanent exclusion. Why: a done-flag left ~3.7 k albums "OK"
  with zero tracks. Ladder untested. **P3 (approved artists) has its own
  24 h cooldown on `last_checked_deezer` so the queue drains and the run
  exits** (a never-empty queue hid a 12-day hang, 2026-05-01); capped by
  `--max-p3-per-run` (200, untested). Guarded by:
  `test_obtenir_novetats_cooldown.py`.
- **The cached Deezer fields (`deezer_nom`, `deezer_nb_album`,
  `deezer_nb_fan`, `deezer_nom_similitud`) follow the artist's current
  principal id: every P3 visit rewrites them.** Why: they were written
  only at first resolve, so a corrected homonym kept the old profile's
  numbers and the ML read them as a penalty (Benitozz, 2026-11-25).
  Guarded by: `test_p3_refreshes_deezer_cache_from_current_principal`.
- **`_create_track` is idempotent on `deezer_id` then ISRC; an ISRC
  collision (`canco_isrc_unique_when_set`) is caught and skipped, never
  aborts the artist's transaction.**
- **Album-alien guard: a track enters under `album.artista` only if
  `own_album OR our_on_track`** (album titular ∈ artist's Deezer ids, or
  one of them among the track's *live* contributors — never
  `contributors_raw`). Titular lookup failure → `own_album=True`
  (conservative). Guarded by: `ingesta/tests/test_album_alie_guard.py`.
- **Contributor-vs-self compares against ALL of the artist's Deezer ids;
  every `ArtistaDeezer` row is fetched, principal first.** Why: multi-
  profile artists (autoedit + label) crashed the cron for 12 h.
- **Deezer id resolution needs an ISRC cross-check or exact name match;
  the source of truth for "has Deezer" is the `ArtistaDeezer` relation
  (`deezer_ids__isnull=True`), not `deezer_no_trobat`.** Guarded by:
  `ingesta/tests/test_obtenir_metadata.py`.
- **Ingest never creates artists for unknown contributors: it defers
  them to `Canco.contributors_raw` (dedup by deezer id, first write
  wins); a contributor whose Deezer id is already ours attaches at once.**
  Materialisation happens at approval
  (`music.services.processar_collaboradors_pendents` →
  `pendent_review=True, auto_descobert=True, font_descoberta=
  "deezer_contributor"`). Guarded by:
  `test_obtenir_metadata.py::test_secondary_contributor_*`,
  `music/tests/test_services.py::TestProcessarCollaboradorsPendents`.

### Pending-queue hygiene
- **Nothing creates pendents from "similar artists" any more.** Last.fm
  was retired on 2026-12-03 (ADR-0018) and its commands and client are
  gone; `ArtistaLastfmSimilar` / `nb_similars_lastfm` are frozen data.
  New pendents come from Deezer collaborators, user proposals and staff.
- **`netejar_pendents_no_ppcc` only sweeps `nb_similars_lastfm = 0`, and
  never a pendent with any `StaffAuditLog` row** (`target_type` is the
  lowercase model name, `"artista"`). Guarded by:
  `music/tests/test_netejar_pendents_no_ppcc.py`.
- **`descobrir_enderrock` is read-only**: it lists the artists of
  Enderrock's weekly «noves cançons en català» that are not approved
  (pendent / descartat / missing) and writes nothing; « i » is never a
  collaboration separator. Why: the sweep above tombstones real artists
  nobody triaged and nothing resurfaces them. Not on cron. Guarded by:
  `ingesta/tests/test_descobrir_enderrock.py`.

### MusicBrainz (`obtenir_metadata_musicbrainz` :30 hourly)
- **Each iteration validates the existing MBID's area before anything
  else, then `resolve_mbid` (rules in `music.md`); a colliding MBID is
  blocklisted instead of raising; `sync_from_mbid` resets stale
  fingerprints at the start of each full cycle (`MB_RGS_PER_RUN`=20
  release-groups per run, round-robin); recon is ISRC first, then
  normalised title ≥0.9; `mb_last_sync` is stamped regardless of
  outcome.** Shared `"ram_heavy"` lock (see `music.md`). Sync internals
  untested (`test_mb_resolve_location.py` covers resolve/validate only).
- **The rotation is aprovats → pendents. Descartats never enter it.**
  Why: they are 14.731 of 24.518 rows kept only for FK integrity, and
  nothing reads their discography — with them in, the queue never
  drains, the hourly run outlives its own hour, the next one skips on
  the lock and the watchdog reports STUCK (22/08/2026: 0 aprovats and
  25 pendents due, 8.604 descartats). Guarded by:
  `ingesta/tests/test_obtenir_metadata_musicbrainz_cua.py::test_la_rotacio_ignora_els_descartats`.

### Whisper (`analitzar_whisper` 04:00)
- **After saving Whisper fields, `auto_aprovar_per_whisper` may approve
  on the spot** (`p_ca > 0.90`, approved anchor). `ram_heavy` lock.
  Guarded by: `music/tests/test_services.py::TestAutoAprovarPerWhisper`.

### Spotify (ADR-0009/0011/0012/0013)
- **Only `UserSpotifyClient` exists** (Client-Credentials removed
  2026-08-16). 429 with a short `Retry-After` sleeps; a long one raises
  `RateLimitedError`. Guarded by: `test_user_spotify_client_throttle.py`.
- **Process A (`actualitzar_playlists_spotify`) is cache-only: it never
  calls `/v1/search`, reads `SpotifyMetadata` in `LOCKED_STATUSES`
  (`found`, `manual`), `--freq daily` ← `TopProvisional`, `--freq
  weekly` ← latest `TopSetmanal`.** Guarded by:
  `test_actualitzar_playlists_spotify.py::test_cache_only_skips_unenriched_cancons`,
  `::test_freq_*`.
- **A song may have several YouTube videos; a video belongs to one
  song.** Art Tracks were matched on the title with parentheses stripped,
  so «X» and «X (Remix)» both took the first video found: 165 videos sat
  on 2+ editions, each scoring the whole week (2026-12-26). Three layers
  hold it now. (1) The database: `canco_art_track_unic` and
  `carril_youtube_video_unic`. (2) One rule decides the owner
  (`ingesta/aparellament_youtube.py`): the video's FULL title equals one
  song's; else, among same-titled songs, the album its description names;
  else the one whose length matches (±2 s); if several do it is one
  recording released twice and the first release keeps it. Discovery
  never hands out a video some song already has. (3) What the rule
  cannot tell is neither guessed nor dropped: a video of a record we do
  not hold is an answer (`NO_ES_NOSTRE`); a real tie is written to
  `VideoPerAparellar` for the assisted pass and then
  `/staff/videos-dubtosos`. «The oldest edition gets it» was tried and is
  wrong 4 times in 10. The one sharing no constraint sees — one song's
  Art Track being another's lane — is `videos_compartits.creuats()`.
  Guarded by: `ingesta/tests/test_videos_compartits.py`.
- **The work-list playlist is also an input** (2026-12-26): at the start
  of its sync, before rewriting it, `ingesta/decisions_spotify.py`
  compares the playlist with what the last sync pushed
  (`SpotifyPlaylist.ultim_contingut`). A song Spotify logged as played is
  approved; a song staff removed is rejected; a song **skipped** — not
  logged, still there, and between listened ones in list order — is
  rejected; anything after the last listened one stays pending. Spotify
  logs only plays that ran most of the track (a skip at 0:40 leaves no
  trace), hence the positional inference; songs above the first listened
  one count as skipped only mid-session (`darrera_escolta_at` within
  4 h). It decides **nothing** when the read fails (missing scopes →
  403), when the playlist comes back empty, or without a previous push.
  The playlist is read through `/playlists/<id>/items` (`/tracks` → 403).
  These are hand decisions (motius `ok` / `desvincular_canco`, audit
  `via=spotify`). Guarded by: `ingesta/tests/test_decisions_spotify.py`.
- **A playlist whose write to Spotify fails makes the run exit non-zero**
  (after trying every playlist). Why: the per-row `last_sync_ok=False`
  was the only trace, the cron exited 0 and `tq-health` showed green for
  a day while a revoked refresh token failed all 12 syncs (2026-11-18).
  Guarded by: `::test_una_sincronitzacio_fallida_no_es_un_run_ok`.
- **Process B (`enriquir_spotify`) is the only writer of the ISRC cache:
  priority tiers (current top → provisional → pending by `ml_confianca`
  → pending oldest → verified backlog); candidate visibility is a LEFT
  JOIN (no row = `not_attempted`); `manual` ids are hydrated but never
  re-searched; ISRC must be non-empty; every run recomputes
  `Artista.spotify_artist_dispersio` (>1 distinct principal Spotify
  artist = Deezer name-collapse signature).** Guarded by:
  `test_enriquir_spotify.py`, `test_enriquir_spotify_hydrate.py`,
  `music/tests/test_spotify_dispersio.py`.
- **Metadata cooldown is one shared file** (`spotify_metadata_cooldown`;
  longest unexpired `resume_at` wins); **playlist sync is OUT of it** —
  a metadata ban must not skip playlist writes. Guarded by:
  `test_spotify_metadata_cooldown.py::test_playlist_sync_does_not_reference_metadata_cooldown`.
- **AIMD backfill controller (`enriquir_spotify_rebuigs`): ban detection
  runs BEFORE expired sentinels are pruned, keys on sentinel mtime read
  as UTC, remembers `last_ban_at` 48 h; `--limit` bypasses without
  touching state.** Cascade: live shortlist → orphans (`--include-orfes`,
  30-day `spotify_lookup_at` memo) → pendents (`--include-pendents`). Guarded by:
  `test_spotify_backfill_controller.py`, `test_enriquir_spotify_rebuigs.py`.

### YouTube (`sembrar_canals_youtube` 02:00 · `descobrir_youtube` 03:00 · `obtenir_senyal_youtube` 06:30)
- **Quota rules the design: `search.list` costs 100/10 000 units.
  `QuotaExhausted` (also the per-metric variant) aborts WITHOUT stamping
  `youtube_checked_at`; a genuine miss IS stamped.** Guarded by:
  `test_youtube.py::test_quota_death_must_not_be_recorded_as_no_channel`,
  `::TestQuota::test_per_metric_quota_is_still_quota`,
  `::test_a_miss_is_remembered_so_we_dont_respend_100_units`.
- **The Art Track channel must carry the literal `- Topic` suffix (any
  known locale) and match the artist by `normalitza_nom_homonim`; the
  band's human channel is never accepted as Topic.** Guarded by:
  `test_youtube.py::TestFindTopicChannel`, `::TestNomsAmbAccents`, `::TestSufixLocalitzat`.
- **Art Track matching = exact normalised title; official-channel
  matching = title as prefix + allowed decoration only (`_conte_titol`);
  containment is never enough.** Guarded by:
  `test_youtube.py::TestDescobrirYoutube::test_matches_art_tracks_by_normalised_title`,
  `::TestConteTitol`.
- **The official channel is never guessed by code** — it comes from a
  MusicBrainz link (`sembrar_canals_youtube`) or a human; absence of a
  link never marks `youtube_canal_revisat`; `/@handle` resolution costs
  a search and stops at `--budget` (4 000); discovery keeps 9 000 and
  remembers a miss 30 days. Guarded by: `test_youtube.py::TestSembrarCanals`,
  `::TestDescobrirYoutube`.
- **Both lanes are revisited daily, not once at discovery: an artist
  resolved last month still gets their later releases matched.** The
  official channel is re-listed (`_amb_canal_oficial`, units). The Art
  Track is searched inside the artist's Topic channel, one title-less
  `search_channel_videos` per ARTIST (100 units, the channel's newest
  50 videos, every pending song of theirs matched at once); only a
  channel that fills the page is then asked song by song. Queue:
  `_cancons_sense_art_track`, newest release first, after the cheap
  phases. Why a search: since
  2026-11 a Topic channel no longer lists its videos (uploads playlist
  "cannot be found", `videoCount` 0) and for a month nothing was
  matched — 0 of 233 new songs — while the run reported OK. A miss is
  stamped (`Canco.youtube_cercat_at`): retried after 2 days while the
  release is ≤14 days old, monthly up to 90 days, never after; a quota
  death stamps nothing. Guarded by: `test_youtube.py::TestArtTrackPerCerca`,
  `::TestCercaDinsDelCanal`, `::TestCarrilOficialDesacoblat`.
- **A song's signal is the SUM of its lanes (Art Track + official
  videos); each snapshot stores `views_per_video`; a lane with no data
  (dead id, hidden `viewCount`) is not counted and does not raise
  `n_videos`; all lanes dead → `error=True, views=NULL`.** Guarded by:
  `test_youtube.py::TestObtenirSenyalYoutube`, `::TestDuesLlanes`.
- **The daily poll also records the Art Track's `publishedAt`
  (`Canco.youtube_publicat_at`), once per song and only for that lane.**
  Why: it dates the recording for the ranking's fresh-release guard
  (`ranking.md`); a hand-uploaded videoclip dates nothing (it can be a
  re-take, a live or a late upload). `videos.list` costs 1 unit per call
  whatever parts it carries, so `snippet` rides along free. Guarded by:
  `test_youtube.py::TestDataDePublicacio`.
- **Staff pasting a Topic channel into the official-channel field
  adopts it as Art Track lane only if the artist has none, and pairs
  songs immediately** (`_cua()` skips artists with a channel). Guarded
  by: `web/tests/test_staff_canal_youtube.py`.

### Instagram suggestions (`suggerir_instagram` 02:30)
- **Writes only `instagram_suggerit`, never `instagram_url`; a handle in
  `instagram_suggerits_descartats` is never re-proposed (veto per handle,
  not per artist).** Guarded by: `ingesta/tests/test_suggerir_instagram.py`.

### Covers (`descarregar_portades` 02:00 · `netejar_portades` Mon 03:00)
- **State is the filesystem, no DB column: present ⇔ the 500 px webp
  sentinel exists** at `<PORTADES_ROOT>/<entitat>/<deezer_id>-<mida>.<fmt>`.
  Writes are atomic (`*.tmp` + rename) and all-or-nothing per entity.
  Guarded by: `ingesta/tests/test_portades.py`.
- **Covers exist for albums and artists only; a song shows its album's
  cover.** Why: a per-song copy was the same image stored twice — 942 MB
  that no page, e-mail or render ever read (2026-12-03). Guarded by:
  `test_portades.py::test_a_song_never_gets_a_cover_of_its_own`.
- **`--limit` counts new downloads only; present covers cost nothing;
  `--entitat all` splits the limit evenly with fall-through; ranking
  entities first; candidates are the public catalogue only.** Guarded by:
  `test_portades.py::test_all_*`, `::test_album_ranking_priority_first`,
  `::test_candidates_exclude_non_public_catalogue`.
- **`netejar_portades` KEEP-set = public catalogue ∪ everything ever in
  `TopSetmanal`** — newsletters embed absolute cover URLs. Guarded by:
  `test_portades.py::test_netejar_prunes_stale_keeps_public_and_ranked`.

## Traps
- The archived Last.fm readings (`/home/topquaranta/archive/senyaldiari-lastfm-2026.csv.gz`)
  are ~2× the real count from 2026-05 to 2026-12-01 (the primary alias
  was summed onto itself). Do not compare numbers across that date.
- Deezer `/artist/{id}/albums` lists albums the artist merely *appears*
  on; without the alien guard a guest feature drags a whole foreign LP in.
- A Deezer album delisting leaves `/track/{id}` returning stale 200 —
  detect dead releases at album level.
- Google's quota day resets 09:00 CEST: any daytime one-off eats the
  next night's discovery budget.
- MB `mb_last_sync` is stamped even on failure — a broken artist is
  retried in 7 days, not next tick.
- The rebuig backfill runs `--shortlist-only --include-orfes` in cron;
  `--include-pendents` is off — validate by hand with `tq-run` first.
- Cover cron once iterated the whole catalogue incl. descartats (1.7 G,
  disk-90 % alert 2026-08-12) — keep candidates bounded.

## Where the detail lives
- code: `ingesta/clients/`, `ingesta/caducitat.py`, `ingesta/portades/`,
  `ingesta/management/commands/`, `music/locks.py`, `bin/tq-run`,
  `deploy/cron.topquaranta`, `deploy/cron-meta.json`
- archived narrative: `docs/archive/architecture/{pipeline,playlists,portades}.md`
- ADRs: 0009, 0010, 0011, 0012, 0013 (Spotify), 0014 (Whisper)
- **A song counts from the first publication of its recording.** `ingesta/reedicions.data_original` gives the oldest date the evidence supports (Deezer's release for the same ISRC, the Art Track's publication, a sister row with the identical title — each more than 60 days before the release — or an ISRC year 3+ years older); an ISRC two years old alone proves nothing. The door: both creation paths (`obtenir_metadata._upsert_track`, `obtenir_novetats`) call `data_alta` (Deezer by ISRC + ISRC year), so a new Canco is born with the original date or, past the window, not born; an existing row never gets younger. `detectar_reedicions --aplicar` corrects the ones already inside (its output is the undo record); verified rows stay, only ineligible, and their ISRC blocks the re-issue. Why: a single from October 2025 inside an April 2026 album charted as new (2026-12-27: 360 of 3.492 live songs). Trap: test ISRCs must carry the current year or the door rejects the fixture. Guarded by: `ingesta/tests/test_reedicions.py`.
