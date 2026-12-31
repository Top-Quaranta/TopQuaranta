"""The weekly index: is the catalogue watched more, and does it grow?

Three series, one row per week (`IndexSetmanal`):

- `visualitzacions`: views of the week the top measured, summed over
  every verified song. Same function the ranking uses, read on the same
  day (the Saturday), so the index and the top never disagree on a week.
  `cancons_mesurades` travels with it: the sum grows when the audience
  grows AND when we match more videos, and only the count tells which.
- `cancons_noves`: verified songs released that week.
- `artistes_debut`: artists whose first week ever in any top is this one.
  Not "first release": the catalogue only reaches back to 2025, so the
  first release we hold says when we started looking, not when they did.

Everything is recomputed on each run: approving a song today changes the
weeks it was already being watched.

The staff reads it by month (`per_mesos`). A week belongs to the month of
its Saturday, the day its views are read.

# Spec: docs/architecture/ranking.md
"""

from __future__ import annotations

import datetime
from collections.abc import Iterable

from django.db import transaction
from django.db.models import Min

from music.models import Canco
from ranking import senyal_youtube
from ranking.models import IndexSetmanal, TopSetmanal

# First published top. The index has nothing to say before it.
PRIMERA_SETMANA = datetime.date(2026, 4, 13)
# The top is computed on Saturday: Monday + 5.
DIA_DEL_TOP = 5
# First day with per-video view detail. A week whose base is older can
# only be compared for part of the catalogue, so it has no total.
INICI_DETALL = datetime.date(2026, 8, 19)


def setmanes_completes(today: datetime.date) -> list[datetime.date]:
    """Mondays from the first top up to the last week whose Saturday has passed."""
    out, setmana = [], PRIMERA_SETMANA
    while setmana + datetime.timedelta(days=DIA_DEL_TOP) <= today:
        out.append(setmana)
        setmana += datetime.timedelta(days=7)
    return out


def _dissabtes_del_mes(any_: int, mes: int) -> int:
    primer = datetime.date(any_, mes, 1)
    dia = primer + datetime.timedelta(days=(DIA_DEL_TOP - primer.weekday()) % 7)
    n = 0
    while dia.month == mes:
        n += 1
        dia += datetime.timedelta(days=7)
    return n


def per_mesos(files: Iterable[IndexSetmanal]) -> list[dict]:
    """The stored weeks added up by month, oldest first.

    `visualitzacions` is None unless every Saturday of the month is stored
    and has a total: a month in progress or with a hole is not a smaller
    month. New songs and debuts add up what there is, so read them next to
    `setmanes` / `setmanes_del_mes`. `cancons_mesurades` is the weekly
    average, since the same songs are measured week after week.
    """
    mesos: dict[tuple[int, int], list[IndexSetmanal]] = {}
    for fila in sorted(files, key=lambda f: f.setmana):
        dissabte = fila.setmana + datetime.timedelta(days=DIA_DEL_TOP)
        mesos.setdefault((dissabte.year, dissabte.month), []).append(fila)

    out = []
    for (any_, mes), setmanes in mesos.items():
        del_mes = _dissabtes_del_mes(any_, mes)
        vistes = [f.visualitzacions for f in setmanes]
        complet = len(setmanes) == del_mes and None not in vistes
        out.append(
            {
                "mes": f"{any_}-{mes:02d}",
                "setmanes": len(setmanes),
                "setmanes_del_mes": del_mes,
                "visualitzacions": sum(vistes) if complet else None,
                "cancons_mesurades": round(
                    sum(f.cancons_mesurades for f in setmanes) / len(setmanes)
                ),
                "cancons_noves": sum(f.cancons_noves for f in setmanes),
                "artistes_debut": sum(f.artistes_debut for f in setmanes),
            }
        )
    return out


def calcular(today: datetime.date | None = None) -> list[IndexSetmanal]:
    """Recompute and store every complete week. Returns the rows, oldest first."""
    today = today or datetime.date.today()
    setmanes = setmanes_completes(today)
    verificades = list(
        Canco.objects.filter(verificada=True).values_list(
            "pk", "data_llancament", "artista_id"
        )
    )
    ids = [pk for pk, _, _ in verificades]

    # {Monday: songs released Monday..Sunday}
    noves: dict[datetime.date, int] = {}
    for _, llancament, _ in verificades:
        if llancament:
            dilluns = llancament - datetime.timedelta(days=llancament.weekday())
            noves[dilluns] = noves.get(dilluns, 0) + 1

    # {Monday: artists whose first top row is that week}. Collaborators
    # are not counted: a row in the top names its main artist.
    debuts: dict[datetime.date, int] = {}
    for fila in (
        TopSetmanal.objects.filter(canco__isnull=False)
        .values("canco__artista_id")
        .annotate(primera=Min("setmana"))
    ):
        debuts[fila["primera"]] = debuts.get(fila["primera"], 0) + 1

    files = []
    for setmana in setmanes:
        dissabte = setmana + datetime.timedelta(days=DIA_DEL_TOP)
        vistes = senyal_youtube.visualitzacions_setmanals(ids, dissabte)
        comparable = dissabte - datetime.timedelta(days=7) >= INICI_DETALL
        files.append(
            IndexSetmanal(
                setmana=setmana,
                # No comparable snapshots is "we do not know", never
                # "nobody watched", and a partial sum is not the week.
                visualitzacions=(
                    round(sum(vistes.values())) if vistes and comparable else None
                ),
                cancons_mesurades=len(vistes),
                cancons_noves=noves.get(setmana, 0),
                artistes_debut=debuts.get(setmana, 0),
            )
        )
    with transaction.atomic():
        IndexSetmanal.objects.all().delete()
        IndexSetmanal.objects.bulk_create(files)
    return files
