"""Title normalisation for matching a track across catalogues.

Born in the Last.fm client (retired 2026-12, ADR-0018); what survives is
the part YouTube discovery uses to match an Art Track to a `Canco`.

# Spec: docs/architecture/ingesta.md
"""

import re

# Suffixes that decorate a title without changing which song it is.
# Each pattern removes the matched suffix (anchored to end of string).
_TRACK_SUFFIX_STRIP = [
    # Parenthetical features / collaborations
    re.compile(
        r"\s*[\(\[]\s*(feat\.?|ft\.?|with|amb|featuring)\s+[^)\]]*[\)\]]\s*$", re.I
    ),
    # Parenthetical version/live/remix/etc tags (single trailing parenthetical)
    re.compile(
        r"\s*[\(\[]\s*("
        r"acoustic|acústica|live|en directe|en viu|directe|directo|"
        r"remix|version|versió|version|remaster(ed)?|"
        r"radio edit|edit|extended|instrumental|"
        r"bonus track|demo|single version|album version"
        r")[^)\]]*[\)\]]\s*$",
        re.I,
    ),
    # Catch-all trailing parenthetical with year reference (e.g. "(en Directe ... 2022)")
    re.compile(r"\s*[\(\[][^)\]]*\b(19|20)\d{2}\b[^)\]]*[\)\]]\s*$"),
    # Dash-separated version/live/etc suffixes
    re.compile(
        r"\s+-\s+("
        r"acoustic|acústica|live|en directe|en viu|directe|directo|"
        r"remix|version|versió|remaster(ed)?|"
        r"radio edit|edit|extended|instrumental|demo|"
        r"single version|album version|bonus track"
        r")\b.*$",
        re.I,
    ),
    # Pipe-separated alternate titles (ex. "Balh Plan de Canejan | Ball Pla
    # de Sort ..."). Last.fm indexes under the first title; drop everything
    # from the pipe onward. Applied only on retry (after the original name
    # failed) so tracks legitimately containing " | " don't lose it on the
    # first attempt.
    re.compile(r"\s*\|\s*.*$"),
]

_UNICODE_PUNCT = {
    "\u2018": "'",  # left single quote
    "\u2019": "'",  # right single quote / apostrophe
    "\u201c": '"',  # left double quote
    "\u201d": '"',  # right double quote
    "\u2013": "-",  # en dash
    "\u2014": "-",  # em dash
}


def _normalize_unicode(text: str) -> str:
    """Replace curly quotes and dashes with ASCII equivalents."""
    for src, dst in _UNICODE_PUNCT.items():
        text = text.replace(src, dst)
    return text


def normalize_track(name: str) -> str:
    """Strip parentheticals and suffixes (feat., remaster…) from a title."""
    name = _normalize_unicode(name)
    prev = None
    while prev != name:
        prev = name
        for pattern in _TRACK_SUFFIX_STRIP:
            name = pattern.sub("", name).strip()
    # Collapse whitespace
    name = re.sub(r"\s+", " ", name).strip()
    return name
