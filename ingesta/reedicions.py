"""When was this recording really first published?

`Canco.data_llancament` is the date of the Deezer release we ingested. A
re-issue resets it: a 2001 recording re-published in October 2026 enters
the top as a novelty, and a 2023 single inside a 2026 album was number
one for its "first" week (2026-12-27 study: 189 of 3.492 live songs).

`data_original` returns the oldest date the evidence supports, or None
when nothing says the song is older than it claims. `data_alta` is the
door: the date a new Canco is born with. `detectar_reedicions` reports
(and with `--aplicar` corrects) the ones already inside.

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

import datetime

# A single released a few weeks before its album is not a re-issue.
MARGE_DIES = 60
# An ISRC is assigned when the master is prepared; records do come out a
# year or two later. Three is where "it took a while" stops being credible.
ANYS_ISRC = 3


def any_isrc(isrc: str, avui: datetime.date) -> int | None:
    """Year the ISRC was assigned (`CC-XXX-YY-NNNNN`), or None."""
    net = (isrc or "").replace("-", "")
    if len(net) != 12 or not net[5:7].isdigit():
        return None
    # Two digits: read as 20YY unless that is in the future (then 19YY).
    y = 2000 + int(net[5:7])
    return y if y <= avui.year else y - 100


def data_original(
    llancament: datetime.date,
    *,
    isrc: str = "",
    deezer_per_isrc: datetime.date | None = None,
    pista_youtube: datetime.date | None = None,
    germana: datetime.date | None = None,
    avui: datetime.date | None = None,
) -> tuple[datetime.date, str] | None:
    """`(date, signal)` of the oldest evidence, or None.

    - `deezer_per_isrc`: release date Deezer gives for the same ISRC.
    - `pista_youtube`: when the Art Track was published.
    - `germana`: release date of another row of ours, same artist and
      identical title.
    - the ISRC year, only when it is `ANYS_ISRC` or more before the
      release; it gives a year, so the song gets its last day.
    """
    avui = avui or datetime.date.today()
    marge = datetime.timedelta(days=MARGE_DIES)
    proves: list[tuple[datetime.date, str]] = []
    if deezer_per_isrc and llancament - deezer_per_isrc > marge:
        proves.append((deezer_per_isrc, "ISRC a Deezer"))
    if pista_youtube and llancament - pista_youtube > marge:
        proves.append((pista_youtube, "pista de YouTube"))
    if germana and llancament - germana > marge:
        proves.append((germana, "fitxa germana"))
    y = any_isrc(isrc, avui)
    if y and llancament.year - y >= ANYS_ISRC:
        proves.append((datetime.date(y, 12, 31), "any de l'ISRC"))
    return min(proves) if proves else None


def data_alta(llancament: datetime.date | None, isrc: str) -> datetime.date | None:
    """Date a new Canco is born with: its release, or the original when
    the ISRC says the recording is older. One Deezer call per new song."""
    if not llancament or not isrc:
        return llancament
    from ingesta.clients import deezer

    r = data_original(
        llancament, isrc=isrc, deezer_per_isrc=deezer.get_release_date_by_isrc(isrc)
    )
    return r[0] if r else llancament
