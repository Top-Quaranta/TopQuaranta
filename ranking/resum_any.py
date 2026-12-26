"""What the tops said about an artist in a year (mail + public page).

Read-only over `TopSetmanal`. Returns None when the artist never charted
that year — callers decide what to show then.

# Spec: docs/architecture/ranking.md
"""

from __future__ import annotations

import datetime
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


MESOS = (
    "gener febrer març abril maig juny juliol agost setembre octubre novembre desembre"
).split()


def _ratxa(setmanes: list) -> dict:
    """Longest run of consecutive chart weeks (dates are ISO Mondays)."""
    millor = (0, None, None)
    inici = prev = None
    n = 0
    for d in sorted(setmanes):
        if prev is not None and (d - prev).days == 7:
            n += 1
        else:
            inici, n = d, 1
        if n > millor[0]:
            millor = (n, inici, d)
        prev = d
    return {"setmanes": millor[0], "inici": millor[1], "final": millor[2]}


def _lloc_entre_artistes(artista_id: int, year: int) -> dict:
    """Where the artist stands by weeks charted among everyone who charted."""
    per_artista: dict[int, set] = defaultdict(set)
    for aid, setmana in TopSetmanal.objects.filter(setmana__year=year).values_list(
        "canco__artista_id", "setmana"
    ):
        per_artista[aid].add(setmana)
    meves = len(per_artista.get(artista_id, ()))
    davant = sum(1 for v in per_artista.values() if len(v) > meves)
    return {"lloc": davant + 1, "de": len(per_artista)}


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
    per_setmana = defaultdict(list)
    per_top = defaultdict(list)
    for f in files:
        per_canco[f.canco_id].append(f)
        per_setmana[f.setmana].append(f)
        per_top[f.territori].append(f)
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

    setmanes = sorted(per_setmana)
    # One point per week: the artist's best position that week, anywhere,
    # and the album of the song that got it (index into `albums`, so the
    # charts can colour each week by record).
    caps = {
        d: min(per_setmana[d], key=lambda f: (f.posicio, f.territori != "PPCC"))
        for d in setmanes
    }
    per_album: dict[int, list] = defaultdict(list)
    for d, f in caps.items():
        if f.canco.album_id:
            per_album[f.canco.album_id].append(f)
    ordre = sorted(per_album, key=lambda a: (-len(per_album[a]), a))
    albums = [
        {
            "nom": per_album[a][0].canco.album.nom,
            "slug": per_album[a][0].canco.album.slug,
            "setmanes": len(per_album[a]),
        }
        for a in ordre
    ]
    linia = [
        {
            "setmana": d,
            "posicio": caps[d].posicio,
            "album": (
                ordre.index(caps[d].canco.album_id) if caps[d].canco.album_id else None
            ),
        }
        for d in setmanes
    ]
    # Week by week, song by song, top by top: what the line chart draws.
    # `punts` are [index into `setmanes`, position]; a week off the chart
    # is simply absent, so the line breaks there.
    # The axis is every week from the first to the last charted one, so
    # time off the charts shows as a gap, not as two neighbouring points.
    eix = [
        setmanes[0] + datetime.timedelta(weeks=i)
        for i in range((setmanes[-1] - setmanes[0]).days // 7 + 1)
    ]
    idx = {d: i for i, d in enumerate(eix)}
    evolucio = []
    for t in sorted(per_top, key=lambda t: (t != "PPCC", -len(per_top[t]))):
        per_c = defaultdict(list)
        for f in per_top[t]:
            per_c[f.canco_id].append(f)
        cs = [
            {
                "nom": fs[0].canco.nom,
                "slug": fs[0].canco.slug,
                "punts": sorted([idx[f.setmana], f.posicio] for f in fs),
            }
            for fs in per_c.values()
        ]
        cs.sort(key=lambda c: (-len(c["punts"]), c["nom"]))
        evolucio.append({"codi": t, "nom": nom_top(t), "cancons": cs})

    mesos = []
    for m in range(1, 13):
        del_mes = [p for p in linia if p["setmana"].month == m]
        mesos.append(
            {
                "mes": MESOS[m - 1],
                "setmanes": len(del_mes),
                "millor_posicio": min((p["posicio"] for p in del_mes), default=None),
            }
        )
    tops = sorted(
        (
            {
                "top": nom_top(t),
                "setmanes": len({f.setmana for f in fs}),
                "millor_posicio": min(f.posicio for f in fs),
            }
            for t, fs in per_top.items()
        ),
        key=lambda x: (-x["setmanes"], x["millor_posicio"]),
    )
    # Views behind those weeks: a song charting in two tops the same week
    # is the same views, so count each (song, week) once.
    vistes: dict[tuple, float] = {}
    for f in files:
        k = (f.canco_id, f.setmana)
        vistes[k] = max(vistes.get(k, 0.0), float(f.weekly_plays or 0))
    primera = min(files, key=lambda f: (f.setmana, f.posicio))
    mes_fort = max((m for m in mesos if m["setmanes"]), key=lambda m: m["setmanes"])
    return {
        "setmanes": len(setmanes),
        "cancons": len(per_canco),
        "numeros1": len({f.setmana for f in files if f.posicio == 1}),
        "millor_posicio": millor.posicio,
        "millor_canco": millor.canco.nom,
        "millor_top": nom_top(millor.territori),
        "llista_cancons": cancons,
        "primera_setmana": setmanes[0],
        "primera_canco": primera.canco.nom,
        "ratxa": _ratxa(setmanes),
        "linia": linia,
        "evolucio": {"setmanes": eix, "tops": evolucio},
        "albums": albums,
        "mesos": mesos,
        "mes_fort": mes_fort["mes"],
        "tops": tops,
        "visualitzacions": int(sum(vistes.values())),
        "top10": len({f.setmana for f in files if f.posicio <= 10}),
        "entre_artistes": _lloc_entre_artistes(artista.pk, year),
    }
