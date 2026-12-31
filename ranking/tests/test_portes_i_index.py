"""Positions 41-100 are kept apart from the archive; the weekly index.

# Spec: docs/architecture/ranking.md
"""

from datetime import date, timedelta
from io import StringIO

import pytest
from django.core.management import call_command
from rest_framework.test import APIClient

from music.models import Album, Artista, Canco, Territori
from ranking import index
from ranking.models import (
    ConfiguracioGlobal,
    IndexSetmanal,
    SenyalYouTube,
    TopPortes,
    TopSetmanal,
)


def _canco(artista, nom, llancament):
    album = Album.objects.create(artista=artista, nom=nom, data_llancament=llancament)
    return Canco.objects.create(
        artista=artista,
        album=album,
        nom=nom,
        data_llancament=llancament,
        verificada=True,
        activa=True,
    )


def _foto(canco, dia, views):
    SenyalYouTube.objects.create(
        canco=canco, data=dia, views=views, n_videos=1, views_per_video={"v": views}
    )


@pytest.mark.django_db
def test_el_top_desa_del_41_en_avall_a_banda():
    ConfiguracioGlobal.objects.create(pk=1)
    cat, _ = Territori.objects.get_or_create(codi="CAT", defaults={"nom": "Catalunya"})
    today = date.today()
    # One artist and one album per song: no monopoly penalty reorders them.
    for i in range(45):
        artista = Artista.objects.create(nom=f"Grup {i}", aprovat=True)
        artista.territoris.add(cat)
        c = _canco(artista, f"Cançó {i}", today - timedelta(days=60))
        _foto(c, today - timedelta(days=7), 1000)
        _foto(c, today, 1000 + 500 * (i + 1))

    for _ in range(2):  # a re-run replaces, never piles up
        call_command("calcular_top", "--territori", "CAT", stdout=StringIO())

    assert sorted(TopSetmanal.objects.values_list("posicio", flat=True)) == list(
        range(1, 41)
    )
    assert sorted(TopPortes.objects.values_list("posicio", flat=True)) == list(
        range(41, 46)
    )
    # The tail is the songs that did NOT make it, each one once.
    assert not set(TopPortes.objects.values_list("canco_id", flat=True)) & set(
        TopSetmanal.objects.values_list("canco_id", flat=True)
    )


@pytest.mark.django_db
def test_l_index_d_una_setmana():
    setmana = index.PRIMERA_SETMANA + timedelta(weeks=30)
    dissabte = setmana + timedelta(days=5)
    a = Artista.objects.create(nom="A", aprovat=True)
    b = Artista.objects.create(nom="B", aprovat=True)
    vella = _canco(a, "Vella", setmana - timedelta(days=100))
    nova = _canco(b, "Nova", setmana + timedelta(days=2))
    pendent = _canco(b, "Pendent", setmana + timedelta(days=2))
    Canco.objects.filter(pk=pendent.pk).update(verificada=False)

    _foto(vella, dissabte - timedelta(days=7), 1000)
    _foto(vella, dissabte, 1700)
    _foto(pendent, dissabte - timedelta(days=7), 0)
    _foto(pendent, dissabte, 9999)
    # A's first top was weeks ago; B enters this week.
    TopSetmanal.objects.create(
        canco=vella,
        territori="CAT",
        setmana=setmana - timedelta(weeks=3),
        posicio=5,
        score_setmanal=1,
    )
    TopSetmanal.objects.create(
        canco=vella, territori="CAT", setmana=setmana, posicio=4, score_setmanal=1
    )
    TopSetmanal.objects.create(
        canco=nova, territori="CAT", setmana=setmana, posicio=9, score_setmanal=1
    )

    index.calcular(today=dissabte)
    index.calcular(today=dissabte)  # idempotent

    fila = IndexSetmanal.objects.get(setmana=setmana)
    assert fila.visualitzacions == 700  # the unverified song does not count
    assert fila.cancons_mesurades == 1
    assert fila.cancons_noves == 1
    assert fila.artistes_debut == 1
    # The week in progress is not there until its Saturday.
    assert not IndexSetmanal.objects.filter(setmana__gt=setmana).exists()
    # A week nobody measured says "unknown", not zero.
    assert (
        IndexSetmanal.objects.get(setmana=index.PRIMERA_SETMANA).visualitzacions is None
    )


@pytest.mark.django_db
def test_una_setmana_sense_detall_a_la_base_no_dona_xifra_parcial():
    a = Artista.objects.create(nom="A", aprovat=True)
    c = _canco(a, "Cançó", date(2026, 6, 1))
    # Totals only, as written before the per-video detail existed.
    for dia, views in ((date(2026, 8, 8), 100), (date(2026, 8, 15), 300)):
        SenyalYouTube.objects.create(canco=c, data=dia, views=views, n_videos=1)
    _foto(c, date(2026, 8, 22), 600)
    _foto(c, date(2026, 8, 29), 1000)

    index.calcular(today=date(2026, 8, 29))

    valors = dict(IndexSetmanal.objects.values_list("setmana", "visualitzacions"))
    assert valors[date(2026, 8, 10)] is None
    assert valors[date(2026, 8, 17)] is None
    assert valors[date(2026, 8, 24)] == 400


@pytest.mark.django_db
def test_un_mes_a_mitges_no_dona_total_de_visualitzacions(django_user_model):
    # September 2026 has four Saturdays; October has five, one stored.
    for dilluns in (
        date(2026, 8, 31),
        date(2026, 9, 7),
        date(2026, 9, 14),
        date(2026, 9, 21),
        date(2026, 9, 28),
    ):
        IndexSetmanal.objects.create(
            setmana=dilluns,
            visualitzacions=100,
            cancons_mesurades=10,
            cancons_noves=2,
            artistes_debut=1,
        )
    staff = django_user_model.objects.create_user(
        username="s", email="s@example.com", password="x", is_staff=True
    )
    client = APIClient()
    assert client.get("/api/v1/staff/index/").status_code == 403
    client.force_authenticate(user=staff)

    setembre, octubre = client.get("/api/v1/staff/index/").json()["results"]

    assert setembre["mes"] == "2026-09"
    assert setembre["visualitzacions"] == 400
    assert setembre["cancons_mesurades"] == 10  # the same songs, not 40
    assert setembre["cancons_noves"] == 8
    assert setembre["artistes_debut"] == 4
    assert octubre["mes"] == "2026-10"
    assert octubre["visualitzacions"] is None
    assert octubre["cancons_noves"] == 2

    # A week without a total leaves its whole month without one.
    IndexSetmanal.objects.filter(setmana=date(2026, 9, 7)).update(visualitzacions=None)
    setembre = client.get("/api/v1/staff/index/").json()["results"][0]
    assert setembre["visualitzacions"] is None
