#!/bin/bash
# scripts/health/youtube_matching.sh
#
# Hourly check (cost: three DB counts; no API call). Alerts when
# `descobrir_youtube` keeps searching for Art Tracks and links none —
# the shape of the month-long silent failure of 2026-11 (LESSONS).
#
# Exit codes:
#   0 = OK
#   1 = WARN (fresh releases waiting and no search made in 3 days)
#   2 = CRIT (>= 20 searches in 3 days, zero matches)
#
# Wraps music.health.check_youtube_matching.

set -u

APP_DIR="${TQ_APP_DIR:-/home/topquaranta/app}"
PY="$APP_DIR/.venv/bin/python"

out=$(
    cd "$APP_DIR" && \
    DJANGO_SETTINGS_MODULE=topquaranta.settings.production \
    "$PY" -m music.health youtube_matching 2>&1
)
code=$?
echo "$out"
exit $code
