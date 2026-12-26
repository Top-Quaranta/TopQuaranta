"""Which song does a YouTube video belong to?

One rule, used by discovery, by the repair of what the old rule left
behind, and by the staff queue: **a song may have several videos, a
video belongs to one song.**

Until 2026-12-26 Art Tracks were matched on the title with its
parentheses stripped, so «Amor perdut» and «Amor perdut (Remix)» both
took the first video found. 143 videos ended up on two or more editions,
each edition scoring the whole week of views. The video is in fact one
edition's, and its own title says which:

  1. the FULL title (version marks included) equals one song's → that one;
  2. several songs carry that exact title → the one whose length matches
     the video's (±2 s); if several do, it is the same recording released
     twice (single, then album) and the first release keeps it;
  3. no song carries the exact title → the same, among the songs whose
     base title (decoration stripped) matches;
  4. the album the Art Track's own description names breaks a tie, and
     says so when the video is of a record we do not hold at all;
  5. anything else is not decided here: it is a doubt, written down
     (`music.VideoPerAparellar`) for the assisted pass and then a person.

# Spec: docs/architecture/ingesta.md
"""

from __future__ import annotations

import datetime
import re
import unicodedata

from ingesta.titols import normalize_track

MARGE_DURADA_S = 2


def titol_ple(s: str) -> str:
    """The whole title, comparable: accents, case and punctuation out,
    every word in — «(Remix)» included."""
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def titol_base(s: str) -> str:
    """The title without its decoration (feat., remaster, parentheses)."""
    return titol_ple(normalize_track(s or ""))


def _durada(canco) -> int:
    return (canco.durada_ms or 0) // 1000


def _primera(cancons):
    return min(cancons, key=lambda c: (c.data_llancament or datetime.date.max, c.pk))


# Reasons that are an answer («this video is of no song we hold»), not a
# doubt: nobody needs to look at them.
NO_ES_NOSTRE = (
    "cap cançó amb aquest títol",
    "la durada no és la d'aquesta cançó",
    "és d'un disc que no tenim",
)


def tria_canco(
    titol_video: str, durada_video: int | None, cancons, album_video: str = ""
) -> tuple:
    """`(canco, how)`; `canco` is None when the video's song cannot be
    told (`how` then says why — see `NO_ES_NOSTRE` for the reasons that
    are final). `cancons` are the artist's songs; `album_video` is what
    the Art Track's own description names."""
    ple = titol_ple(titol_video)
    exactes = [c for c in cancons if titol_ple(c.nom) == ple]
    if len(exactes) == 1:
        return exactes[0], "títol"
    base = titol_base(titol_video)
    candidats = exactes or [c for c in cancons if titol_base(c.nom) == base]
    if not candidats:
        return None, "cap cançó amb aquest títol"
    if len(candidats) == 1:
        # One song under this base title and the video is a decorated
        # form of it («X (feat. Y)»). A length that plainly differs means
        # another recording (a remix we do not hold): not this song.
        c = candidats[0]
        if durada_video and _durada(c) and abs(_durada(c) - durada_video) > 15:
            return None, "la durada no és la d'aquesta cançó"
        return c, "títol base"
    del_disc = []
    if album_video:
        album = titol_ple(album_video)
        del_disc = [
            c for c in candidats if c.album_id and titol_ple(c.album.nom) == album
        ]
        if len(del_disc) == 1:
            return del_disc[0], "àlbum"
    if not durada_video:
        return None, "cal la durada"
    iguals = [
        c
        for c in candidats
        if _durada(c) and abs(_durada(c) - durada_video) <= MARGE_DURADA_S
    ]
    if len(iguals) == 1:
        return iguals[0], "durada"
    if len(iguals) > 1 and len({titol_ple(c.nom) for c in iguals}) == 1:
        return _primera(iguals), "mateixa gravació, primera edició"
    if album_video and not del_disc:
        # YouTube names the record and none of these editions is on it.
        return None, "és d'un disc que no tenim"
    return None, "diverses edicions possibles"


def tria_edicio_del_videoclip(titol_video: str, cancons):
    """Which edition gets a video of the band's own channel.

    `cancons` are the editions whose base title the video carries. A
    videoclip is the song's, not one edition's: when the video names a
    version («… (Directe al Palau)») and an edition is called that, it is
    that edition's; otherwise it goes to the first release. None when no
    song matches."""
    if not cancons:
        return None
    ple = titol_ple(titol_video)
    anomenades = [c for c in cancons if titol_ple(c.nom) in ple]
    if anomenades:
        mes_llarg = max(len(titol_ple(c.nom)) for c in anomenades)
        return _primera([c for c in anomenades if len(titol_ple(c.nom)) == mes_llarg])
    return _primera(cancons)
