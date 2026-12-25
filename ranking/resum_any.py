"""What the tops said about an artist in a year (mail + public page).

Read-only over `TopSetmanal`. Returns None when the artist never charted
that year — callers decide what to show then.

# Spec: docs/architecture/ranking.md
"""

from __future__ import annotations

from collections import defaultdict

from ranking.models import TopSetmanal
from social.narrative.utils import TERRITORI_DE


def nom_top(territori: str) -> str:
    # PPCC is shown as «Global» everywhere (never "PPCC" to a reader); the
    # rest reuse the social captions' forms so the preposition contracts
    # («del País Valencià», «de les Illes Balears»).
    if territori == "PPCC":
        return "top global"
    de = TERRITORI_DE.get(territori, "d'altres territoris")
    return f"top {de}"


def resum(artista, year: int) -> dict | None:
    files = list(
        TopSetmanal.objects.filter(
            canco__artista=artista, setmana__year=year
        ).select_related("canco__album")
    )
    if not files:
        return None
    millor = min(files, key=lambda f: (f.posicio, f.territori != "PPCC"))
    per_canco = defaultdict(list)
    for f in files:
        per_canco[f.canco_id].append(f)
    cancons = []
    for fs in per_canco.values():
        m = min(fs, key=lambda f: (f.posicio, f.territori != "PPCC"))
        cancons.append(
            {
                "nom": m.canco.nom,
                "slug": m.canco.slug,
                "album_slug": m.canco.album.slug if m.canco.album_id else "",
                "imatge_url": m.canco.album.imatge_url if m.canco.album_id else "",
                "millor_posicio": m.posicio,
                "millor_top": nom_top(m.territori),
                "setmanes": len({f.setmana for f in fs}),
            }
        )
    cancons.sort(key=lambda c: (c["millor_posicio"], -c["setmanes"]))
    return {
        "setmanes": len({f.setmana for f in files}),
        "cancons": len(per_canco),
        "numeros1": len({f.setmana for f in files if f.posicio == 1}),
        "millor_posicio": millor.posicio,
        "millor_canco": millor.canco.nom,
        "millor_top": nom_top(millor.territori),
        "llista_cancons": cancons,
        "primera_setmana": min(f.setmana for f in files),
    }
