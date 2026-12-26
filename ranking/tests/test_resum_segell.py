"""A label's year counts its own releases only, under any spelling."""

import datetime

import pytest
from rest_framework.test import APIClient

from music.models import Album, Artista, Canco
from ranking.models import TopSetmanal
from ranking.resum_segell import nom_segell, segells, slug_segell


def test_distributor_suffixes_and_non_labels_fold_away():
    assert slug_segell("Halley Records distributed by Altafonte") == "halley-records"
    assert slug_segell("Halley Records") == "halley-records"
    assert slug_segell("Produccions BLAU S.L") == "produccions-blau"
    assert nom_segell("produccions-blau", "Produccions BLAU S.L") == "Produccions Blau"
    assert nom_segell("casa-nova", "Casa Nova, S.A.") == "Casa Nova"
    for cap in ("", "?", "Independent", "La Cúpula Music", "7472782 Records DK"):
        assert slug_segell(cap) == ""


def _top(canco, setmana, posicio):
    TopSetmanal.objects.create(
        territori="VAL", setmana=setmana, posicio=posicio, score_setmanal=1, canco=canco
    )


@pytest.mark.django_db
def test_label_year_counts_only_songs_released_under_it():
    a = Artista.objects.create(nom="Una", slug="una", aprovat=True)
    b = Artista.objects.create(nom="Dos", slug="dos", aprovat=True)
    d = datetime.date(2026, 6, 1)
    dins = []
    for i, (art, label) in enumerate(
        [(a, "Casa Records"), (b, "Casa Records distributed by X"), (a, "Altra")]
    ):
        al = Album.objects.create(
            nom=f"D{i}", slug=f"d{i}", artista=art, label=label, data_llancament=d
        )
        c = Canco.objects.create(nom=f"C{i}", slug=f"c{i}", artista=art, album=al)
        _top(c, d + datetime.timedelta(weeks=i), 1 + i * 4)
        dins.append(c)
    # a self-release under the artist's own name is not a label
    propi = Album.objects.create(
        nom="P", slug="p", artista=b, label="Dos", data_llancament=d
    )
    _top(Canco.objects.create(nom="CP", slug="cp", artista=b, album=propi), d, 2)

    r = APIClient().get("/api/v1/segells/casa-records/any/2026/").json()
    assert r["nom"] == "Casa Records"
    assert r["resum"]["artistes"] == 2 and r["resum"]["cancons"] == 2
    assert r["resum"]["setmanes"] == 2 and r["resum"]["numeros1"] == 1
    assert [x["nom"] for x in r["resum"]["llista_cancons"]] == ["C0", "C1"]
    assert APIClient().get("/api/v1/segells/no-existeix/any/2026/").status_code == 404

    fila = next(f for f in segells(2026) if f["slug"] == "casa-records")
    assert fila["artistes"] == 2 and fila["al_top"] == 2
    assert not any(f["slug"] == "dos" for f in segells(2026))
