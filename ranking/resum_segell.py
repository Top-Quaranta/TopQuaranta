"""What the tops said about a record label in a year (public page + staff).

There is no label model: a label is the set of `Album.label` strings that
normalise to the same slug (Deezer writes «Halley Records» and «Halley
Records distributed by Altafonte» for the same house).

# ponytail: labels are read from album strings on every call (a few
# thousand distinct values, cached per page); a Segell model when staff
# needs to merge or rename them by hand.

# Spec: docs/architecture/ranking.md
"""

from __future__ import annotations

import re
from collections import defaultdict

from django.utils.text import slugify

from music.models import Album
from ranking.models import TopSetmanal
from ranking.resum_any import _ratxa, nom_top

# Not labels: distributors and «no label» markers Deezer fills in.
NO_SEGELLS = {
    "",
    "independent",
    "independiente",
    "la-cupula-music",
    "recordjet",
    "distrokid",
    "tunecore",
    "cd-baby",
    "ditto-music",
    "amuse",
    "altafonte",
    "believe",
    "onerpm",
}
_CUA = re.compile(
    r"\s*(distributed by|under exclusive|exclusively distributed|[/,;|]).*$", re.I
)
_RUIDO = re.compile(r"^(\d+\s+)?records dk\d*$|^\d+$", re.I)
# Company suffixes are not part of the name («Produccions BLAU S.L»).
_SOCIETAT = re.compile(r"[\s,]+s\.?\s?(l|a)\.?(\s?u\.?)?$", re.I)
# How the house writes its own name, where Deezer's spelling is not it.
NOMS = {
    "produccions-blau": "Produccions Blau",
    "propaganda-pel-fet": "Propaganda pel Fet!",
    "musica-global": "Música Global",
    "montebello": "Montebello",
    "guspira-records": "Guspira Records",
}


def _net(label: str) -> str:
    return _SOCIETAT.sub("", _CUA.sub("", label or "").strip()).strip()


def nom_segell(slug: str, label: str) -> str:
    return NOMS.get(slug) or _net(label)


def slug_segell(label: str) -> str:
    """Slug of the label an album string belongs to; "" when it is none."""
    net = _net(label)
    if not net or net == "?" or _RUIDO.match(net):
        return ""
    s = slugify(net)
    return "" if s in NO_SEGELLS else s


def _variants() -> dict[str, list[str]]:
    """slug → every label string that maps to it."""
    out: dict[str, list[str]] = defaultdict(list)
    for label in (
        Album.objects.exclude(label__in=("", "?"))
        .values_list("label", flat=True)
        .distinct()
    ):
        s = slug_segell(label)
        if s:
            out[s].append(label)
    return out


def _es_autoedicio(label: str, artista_nom: str) -> bool:
    return slugify(label) == slugify(artista_nom)


def segells(year: int) -> list[dict]:
    """Every label with at least two artists, most charted first (staff)."""
    al_top = set(
        TopSetmanal.objects.filter(setmana__year=year).values_list(
            "canco__artista_id", flat=True
        )
    )
    artistes: dict[str, set] = defaultdict(set)
    nom: dict[str, str] = {}
    for label, aid, anom in Album.objects.filter(
        artista__aprovat=True, descartat=False, data_llancament__year__gte=year - 1
    ).values_list("label", "artista_id", "artista__nom"):
        s = slug_segell(label)
        if not s or _es_autoedicio(label, anom):
            continue
        artistes[s].add(aid)
        nom.setdefault(s, nom_segell(s, label))
    files = [
        {
            "slug": s,
            "nom": nom[s],
            "artistes": len(ids),
            "al_top": len(ids & al_top),
        }
        for s, ids in artistes.items()
        if len(ids) > 1
    ]
    files.sort(key=lambda f: (-f["al_top"], -f["artistes"], f["nom"].lower()))
    return files


def resum(slug: str, year: int) -> dict | None:
    """The label's year: only songs from albums released under it."""
    labels = _variants().get(slug)
    if not labels:
        return None
    files = list(
        TopSetmanal.objects.filter(
            setmana__year=year, canco__album__label__in=labels
        ).select_related("canco__artista", "canco__album")
    )
    files = [
        f for f in files if not _es_autoedicio(f.canco.album.label, f.canco.artista.nom)
    ]
    nom = nom_segell(slug, labels[0])
    if not files:
        return {"nom": nom, "resum": None}
    per_artista = defaultdict(list)
    per_canco = defaultdict(list)
    for f in files:
        per_artista[f.canco.artista_id].append(f)
        per_canco[f.canco_id].append(f)

    def cap(fs):
        return min(fs, key=lambda f: (f.posicio, f.territori != "PPCC"))

    artistes = []
    for fs in per_artista.values():
        m = cap(fs)
        artistes.append(
            {
                "nom": m.canco.artista.nom,
                "slug": m.canco.artista.slug,
                # No artist photo → the cover of their best song.
                "imatge_url": m.canco.artista.imatge_url
                or m.canco.album.imatge_url
                or "",
                "setmanes": len({f.setmana for f in fs}),
                "millor_posicio": m.posicio,
                "millor_canco": m.canco.nom,
                "millor_top": nom_top(m.territori),
            }
        )
    artistes.sort(key=lambda a: (-a["setmanes"], a["millor_posicio"]))
    cancons = []
    for fs in per_canco.values():
        m = cap(fs)
        cancons.append(
            {
                "nom": m.canco.nom,
                "slug": m.canco.slug,
                "artista": m.canco.artista.nom,
                "artista_slug": m.canco.artista.slug,
                "album_slug": m.canco.album.slug,
                "imatge_url": m.canco.album.imatge_url or "",
                "setmanes": len({f.setmana for f in fs}),
                "millor_posicio": m.posicio,
                "millor_top": nom_top(m.territori),
            }
        )
    cancons.sort(key=lambda c: (c["millor_posicio"], -c["setmanes"]))
    setmanes = sorted({f.setmana for f in files})
    millor = cap(files)
    # One point per week: how many of the label's songs were on any chart.
    linia = [
        {
            "setmana": d,
            "cancons": len({f.canco_id for f in files if f.setmana == d}),
            "posicio": min(f.posicio for f in files if f.setmana == d),
        }
        for d in setmanes
    ]
    return {
        "nom": nom,
        "resum": {
            "setmanes": len(setmanes),
            "artistes": len(per_artista),
            "cancons": len(per_canco),
            "numeros1": len({f.setmana for f in files if f.posicio == 1}),
            "top10": len({f.setmana for f in files if f.posicio <= 10}),
            "millor_posicio": millor.posicio,
            "millor_canco": millor.canco.nom,
            "millor_artista": millor.canco.artista.nom,
            "millor_top": nom_top(millor.territori),
            "ratxa": _ratxa(setmanes),
            "linia": linia,
            "llista_artistes": artistes,
            "llista_cancons": cancons,
        },
    }
