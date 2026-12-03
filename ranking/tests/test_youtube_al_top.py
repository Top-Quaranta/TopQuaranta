"""YouTube is the signal of the ranking.

Until 2026-12 it was the second source next to Last.fm, combined as
`plays × weight + views`. Last.fm closed its API and was retired
(ADR-0018): the chart now reads weekly YouTube views and nothing else.
What these tests hold is what a week of views IS — and that the frozen
Last.fm table can never put a song on the chart again.
"""

from __future__ import annotations

import datetime

import pytest

from music.models import Album, Artista, Canco, Territori
from ranking.algorisme import calcular_top_territori
from ranking.models import ConfiguracioGlobal, SenyalDiari, SenyalYouTube

AVUI = datetime.date.today()
FA_UNA_SETMANA = AVUI - datetime.timedelta(days=7)


@pytest.fixture
def cfg(db):
    c, _ = ConfiguracioGlobal.objects.get_or_create(pk=1)
    return c


def _canco(nom, terr="VAL"):
    t, _ = Territori.objects.get_or_create(codi=terr, defaults={"nom": terr})
    a = Artista.objects.create(nom=f"A {nom}", lastfm_nom=f"A {nom}", aprovat=True)
    a.territoris.add(t)
    alb = Album.objects.create(
        artista=a, nom="D", data_llancament=AVUI - datetime.timedelta(days=30)
    )
    return Canco.objects.create(
        artista=a,
        album=alb,
        nom=nom,
        data_llancament=AVUI - datetime.timedelta(days=30),
        verificada=True,
        activa=True,
    )


def _youtube(canco, delta, *, dies=7, detall=True):
    """Two snapshots `dies` apart. `dies` also sets how old the history
    looks, which is what decides whether the source counts at all."""
    base_data = AVUI - datetime.timedelta(days=dies)
    for data, v in ((base_data, 5_000), (AVUI, 5_000 + delta)):
        SenyalYouTube.objects.create(
            canco=canco,
            data=data,
            views=v,
            n_videos=1,
            views_per_video={"v1": v} if detall else {},
            error=False,
        )


def _ids(territori="VAL"):
    return {r["canco_id"] for r in calcular_top_territori(territori)}


# ── What puts a song on the chart ──────────────────────────────────


@pytest.mark.django_db
def test_a_week_of_views_charts_and_more_views_rank_higher(cfg):
    poc = _canco("Poc")
    _youtube(poc, 300)
    molt = _canco("Molt")
    _youtube(molt, 9_000)

    ordre = [r["canco_id"] for r in calcular_top_territori("VAL")]
    assert ordre == [molt.pk, poc.pk]


@pytest.mark.django_db
def test_a_song_nobody_watched_does_not_chart(cfg):
    """A flat counter is zero views this week, however big it is."""
    parada = _canco("Parada")
    _youtube(parada, 0)
    _youtube(_canco("Mirada"), 500)

    assert parada.pk not in _ids()


@pytest.mark.django_db
def test_last_fm_readings_put_nothing_on_the_chart(cfg):
    """Last.fm stopped on 2026-12-01 and its table stays in the database.
    However healthy the stored counters look, they are not this week: a
    song with only Last.fm readings is a song with no signal."""
    nomes_lastfm = _canco("Només Last.fm")
    for dies, v in ((7, 1000), (3, 4000), (0, 9000)):
        SenyalDiari.objects.create(
            canco=nomes_lastfm,
            data=AVUI - datetime.timedelta(days=dies),
            lastfm_playcount=v,
            error=False,
        )
    mirada = _canco("Mirada")
    _youtube(mirada, 500)

    assert _ids() == {mirada.pk}


# ── What is not a week of views ────────────────────────────────────


@pytest.mark.django_db
def test_a_lane_that_appeared_this_week_does_not_count_as_views(cfg):
    """The guard that took two attempts to get right, now where the
    chart itself reads it. A song that gained a video jumps by that
    video's lifetime count; Andreu Valor went from 140 to 88.450 in a
    night and would have led the Valencian chart on 17 real views."""
    canco = _canco("Carril nou")
    SenyalYouTube.objects.create(
        canco=canco,
        data=FA_UNA_SETMANA,
        views=140,
        n_videos=1,
        views_per_video={"art": 140},
        error=False,
    )
    SenyalYouTube.objects.create(
        canco=canco,
        data=AVUI,
        views=88_450,
        n_videos=4,
        views_per_video={"art": 157, "clip1": 80_000, "clip2": 8_000, "clip3": 293},
        error=False,
    )

    # Només els 17 de l'Art Track compten, i no arriben al terra.
    assert canco.pk not in _ids()


@pytest.mark.django_db
def test_swapping_a_video_does_not_count_either(cfg):
    """`n_videos` is unchanged here, so only the per-video detail can
    catch it (Miquel, 2026-08-18)."""
    canco = _canco("Substitució")
    SenyalYouTube.objects.create(
        canco=canco,
        data=FA_UNA_SETMANA,
        views=1_010,
        n_videos=3,
        views_per_video={"a": 500, "b": 500, "menut": 10},
        error=False,
    )
    SenyalYouTube.objects.create(
        canco=canco,
        data=AVUI,
        views=51_000,
        n_videos=3,
        views_per_video={"a": 500, "b": 500, "gran": 50_000},
        error=False,
    )

    assert canco.pk not in _ids()
