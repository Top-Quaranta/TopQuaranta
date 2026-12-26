"""Share cards for «El <any> de X als tops» (Instagram stories, 1080x1920).

Two cards from the same summary (`ranking.resum_any.resum`):
  1. the year in figures (weeks, best position, songs, streak);
  2. the charts (best position week by week, weeks per month).

Geometry lives in `any_design/any-tokens.json`; colours and fonts are the
feed's (`feed_redesign`), so a palette change propagates here.

# Spec: docs/architecture/social.md
"""

from __future__ import annotations

import functools
import json
from pathlib import Path

from PIL import Image

from ranking.resum_any import MESOS
from social import feed_redesign as F
from social import render_core as R


@functools.lru_cache(maxsize=1)
def tokens() -> dict:
    return json.loads(
        (Path(__file__).parent / "any_design" / "any-tokens.json").read_text()
    )


def _base(territori: str | None) -> tuple[Image.Image, tuple, tuple]:
    T = tokens()
    brand = F.tokens()["brand"]
    t = F.territori(territori)
    img = R.radial_bg(
        tuple(T["size"]),
        t["deep"],
        brand["ink"],
        T["glow"]["center"],
        T["glow"]["radii"],
    )
    R.apply_grain(img, T["grain"], seed=2026)
    # Top-RIGHT: when an artist shares the card, Instagram draws their
    # avatar and handle over the top-left corner.
    R.paste_logo(
        img,
        h=T["logo"]["h"],
        x=T["size"][0] - T["margin"],
        y=T["logo"]["y"],
        align="right",
        hex_color="#ffffff",
    )
    return img, F._col(brand["yellow"]), F._col(brand["white"])


def _cap(img, year: int, nom: str, yellow, white) -> None:
    T = tokens()
    W = T["size"][0]
    m = T["margin"]
    R.draw_text(
        img,
        m,
        0,
        f"el {year} de",
        F._font("instrument", T["kicker"]["size"]),
        yellow,
        cap_top=T["kicker"]["cap_top"],
    )
    # Shrink the name until it fits the width (long names stay on one line).
    size = T["name"]["size"]
    text = nom.upper()
    while size > T["name"]["min_size"]:
        f = F._font("anton", size)
        if f.getlength(text) <= W - 2 * m:
            break
        size -= 6
    R.draw_text(
        img, m, 0, text, F._font("anton", size), white, cap_top=T["name"]["cap_top"]
    )


def _peu(img, year: int, slug: str, yellow, white) -> None:
    T = tokens()
    W = T["size"][0]
    fo = T["footer"]
    url = f"topquaranta.cat/any/{year}/{slug}"
    size = fo["url"]
    while size > fo["url_min"] and (
        F._font("bricolage", size, 700).getlength(url) > W - 2 * T["margin"]
    ):
        size -= 2
    R.draw_text(
        img,
        W / 2,
        fo["y"],
        url,
        F._font("bricolage", size, 700),
        yellow,
        align="center",
    )
    R.draw_text(
        img,
        W / 2,
        fo["beta_y"],
        "música en català · dades en beta",
        F._font("instrument", fo["beta"]),
        (*white[:3], 170),
        align="center",
    )


def build_xifres(
    nom: str, slug: str, year: int, r: dict, territori=None
) -> Image.Image:
    """Card 1: four big figures + the best moment."""
    T = tokens()
    img, yellow, white = _base(territori)
    _cap(img, year, nom, yellow, white)
    W, m, K = T["size"][0], T["margin"], T["kpis"]
    kpis = [
        (
            str(r["setmanes"]),
            "setmanes al top" if r["setmanes"] != 1 else "setmana al top",
        ),
        (f"#{r['millor_posicio']}", "millor posició"),
        (str(r["cancons"]), "cançons" if r["cancons"] != 1 else "cançó"),
        (
            (str(r["numeros1"]), "setmanes al número 1")
            if r["numeros1"] > 1
            else (str(r["ratxa"]["setmanes"]), "setmanes seguides")
        ),
    ]
    cw = (W - 2 * m - K["gap"]) / 2
    for i, (n, label) in enumerate(kpis):
        x = m + (i % 2) * (cw + K["gap"])
        y = K["top"] + (i // 2) * (K["row_h"] + K["gap"])
        R.rect(
            img,
            (x, y, x + cw, y + K["row_h"]),
            fill=(255, 255, 255, 22),
            radius=K["radius"],
        )
        R.draw_text(
            img,
            x + K["pad"],
            0,
            n,
            F._font("anton", K["numeral"]),
            yellow,
            cap_top=y + K["pad"],
        )
        R.draw_text(
            img,
            x + K["pad"],
            y + K["row_h"] - K["pad"] - K["label"],
            label,
            F._font("bricolage", K["label"], 700),
            white,
        )
    M = T["moment"]
    f = F._font("instrument", M["size"])
    from PIL import ImageDraw

    d = ImageDraw.Draw(img)
    text = f"Millor moment: «{r['millor_canco']}», al lloc {r['millor_posicio']} del {r['millor_top']}."
    for i, line in enumerate(R.wrap(d, text, f, W - 2 * m)[: M["max_lines"]]):
        R.draw_text(img, m, M["top"] + i * M["line_h"], line, f, white)
    _peu(img, year, slug, yellow, white)
    return img.convert("RGB")


def build_grafiques(
    nom: str, slug: str, year: int, r: dict, territori=None
) -> Image.Image:
    """Card 2: best position week by week + weeks per month."""
    T = tokens()
    img, yellow, white = _base(territori)
    _cap(img, year, nom, yellow, white)
    W, m, C = T["size"][0], T["margin"], T["chart"]
    gris = (*white[:3], 120)

    R.draw_text(
        img, m, C["top"], "SETMANA A SETMANA", F._font("anton", C["title"]), white
    )
    R.draw_text(
        img,
        m,
        C["top"] + C["title"] + 22,
        "la millor posició de cada setmana · un color per àlbum",
        F._font("instrument", C["note"]),
        gris,
    )
    linia = r["linia"]
    cols, altres = colors_album(yellow, white)

    def col(i):
        return cols[i] if i is not None and i < len(cols) else altres

    top = C["top"] + C["title"] + C["note"] + 70
    h = C["h"] - (C["title"] + C["note"] + 70)
    bw = min(34.0, (W - 2 * m - C["gap"] * (len(linia) - 1)) / max(1, len(linia)))
    for i, p in enumerate(linia):
        bh = max(C["min_bar"], h * (41 - min(p["posicio"], 40)) / 40)
        x = m + i * (bw + C["gap"])
        R.rect(
            img,
            (x, top + h - bh, x + bw, top + h),
            fill=col(p.get("album")),
            radius=C["radius"],
        )
    # Legend: one dot + name per album, wrapped, as many as fit.
    L = T["legend"]
    f = F._font("bricolage", L["size"], 700)
    x, y = m, top + h + L["gap_top"]
    for i, a in enumerate(r.get("albums", [])[: len(cols)]):
        nom_a = (
            a["nom"]
            if len(a["nom"]) <= L["max_chars"]
            else a["nom"][: L["max_chars"] - 1] + "…"
        )
        w = L["dot"] + 12 + f.getlength(nom_a) + L["gap"]
        if x + w - L["gap"] > W - m:
            x, y = m, y + L["line_h"]
            if y >= top + h + L["gap_top"] + L["line_h"] * L["max_lines"]:
                break
        R.rect(
            img,
            (x, y + 6, x + L["dot"], y + 6 + L["dot"]),
            fill=col(i),
            radius=L["dot"] // 2,
        )
        R.draw_text(img, x + L["dot"] + 12, y, nom_a, f, white)
        x += w

    Me = T["mesos"]
    R.draw_text(img, m, Me["top"], "MES A MES", F._font("anton", Me["title"]), white)
    mesos = [
        x
        for x in r["mesos"]
        if x["setmanes"] or x["mes"] not in ("gener", "febrer", "març")
    ]
    mx = max(1, *(x["setmanes"] for x in mesos))
    top = Me["top"] + Me["title"] + 60
    h = Me["h"] - (Me["title"] + 60) - Me["label"] - 16
    bw = (W - 2 * m - Me["gap"] * (len(mesos) - 1)) / len(mesos)
    for i, x_ in enumerate(mesos):
        x = m + i * (bw + Me["gap"])
        bh = h * x_["setmanes"] / mx
        if x_["setmanes"]:
            # Stacked by album, in legend order from the bottom.
            n_mes = MESOS.index(x_["mes"]) + 1
            del_mes = [p.get("album") for p in linia if p["setmana"].month == n_mes]
            claus = sorted(set(del_mes), key=lambda k: (k is None, k))
            y0 = top + h
            for k in claus:
                seg = h * del_mes.count(k) / mx
                R.rect(img, (x, y0 - seg, x + bw, y0), fill=col(k), radius=Me["radius"])
                y0 -= seg
            R.draw_text(
                img,
                x + bw / 2,
                top + h - bh - Me["value"] - 10,
                str(x_["setmanes"]),
                F._font("bricolage", Me["value"], 800),
                white,
                align="center",
            )
        else:
            R.rect(
                img, (x, top + h - 4, x + bw, top + h), fill=(*white[:3], 50), radius=2
            )
        R.draw_text(
            img,
            x + bw / 2,
            top + h + 16,
            x_["mes"][:3].upper(),
            F._font("bricolage", Me["label"], 700),
            gris,
            align="center",
        )
    _peu(img, year, slug, yellow, white)
    return img.convert("RGB")


# ponytail: series colours borrow the territory accents (the only
# categorical palette in the tokens); past 5 albums the rest share grey.
SERIES = ("VAL", "BAL", "CNO", "CAT", "AND")


def colors_album(yellow, white) -> tuple[list, tuple]:
    """(colour per album index, colour for everything else)."""
    cols = [yellow] + [F._col(F.territori(t)["accent"]) for t in SERIES[1:]]
    return cols, (*white[:3], 120)


BUILDERS = {1: build_xifres, 2: build_grafiques}
