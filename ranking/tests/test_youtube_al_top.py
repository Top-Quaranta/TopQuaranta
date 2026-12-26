"""YouTube is the signal of the ranking.

Until 2026-12 it was the second source next to Last.fm, combined as
`plays × weight + views`. Last.fm closed its API and was retired
(ADR-0018): the chart now reads weekly YouTube views and nothing else.
What these tests hold is what a week of views IS.
"""

from __future__ import annotations

import datetime

import pytest

from music.models import Album, Artista, Canco, Territori
from ranking.algorisme import calcular_top_territori
from ranking.models import ConfiguracioGlobal, SenyalYouTube

AVUI = datetime.date.today()
FA_UNA_SETMANA = AVUI - datetime.timedelta(days=7)


@pytest.fixture
def cfg(db):
    c, _ = ConfiguracioGlobal.objects.get_or_create(pk=1)
    return c


def _canco(nom, terr="VAL"):
    t, _ = Territori.objects.get_or_create(codi=terr, defaults={"nom": terr})
    a = Artista.objects.create(nom=f"A {nom}", aprovat=True)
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
            # one video per song: a shared id would be the same video
            views_per_video={f"v{canco.pk}": v} if detall else {},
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


# ── A premiere does not wait for a baseline ────────────────────────


def _art_track(canco, *, publicat_fa, video="art"):
    Canco.objects.filter(pk=canco.pk).update(
        youtube_video_id=video,
        youtube_publicat_at=AVUI - datetime.timedelta(days=publicat_fa),
    )


def _foto(canco, dies_enrere, detall):
    SenyalYouTube.objects.create(
        canco=canco,
        data=AVUI - datetime.timedelta(days=dies_enrere),
        views=sum(detall.values()),
        n_videos=len(detall),
        views_per_video=detall,
        error=False,
    )


def _senyal(canco):
    return {r["canco_id"]: r["weekly_plays"] for r in calcular_top_territori("VAL")}[
        canco.pk
    ]


@pytest.mark.django_db
def test_an_art_track_born_this_week_counts_from_its_first_reading(cfg):
    """Everything a three-day-old video has, it earned this week. Waiting
    four days for a baseline made every premiere miss its first Saturday."""
    estrena = _canco("Estrena")
    _art_track(estrena, publicat_fa=3)
    _foto(estrena, 0, {"art": 900})

    assert _senyal(estrena) == 900


@pytest.mark.django_db
def test_an_old_video_with_a_single_reading_still_waits(cfg):
    """The exception is the publication date, not the missing baseline:
    a first reading of an old video is its lifetime, not its week. This
    is the re-issue that Last.fm kept letting through."""
    reedicio = _canco("Reedició")
    _art_track(reedicio, publicat_fa=400)
    _foto(reedicio, 0, {"art": 50_000})
    _youtube(_canco("Mirada"), 500)

    assert reedicio.pk not in _ids()


@pytest.mark.django_db
def test_a_fresh_art_track_is_counted_once_and_never_rescaled(cfg):
    """With a baseline in hand the delta would rescale five days to
    seven. The whole counter is the fact; it must not be inflated nor
    added on top of its own delta."""
    estrena = _canco("Estrena")
    _art_track(estrena, publicat_fa=6)
    _foto(estrena, 5, {"art": 100})
    _foto(estrena, 0, {"art": 700})

    assert _senyal(estrena) == 700


@pytest.mark.django_db
def test_only_the_art_track_is_trusted_to_be_new(cfg):
    """We hold no publication date for the artist's own videos, so a clip
    attached this week brings nothing — it may be years old."""
    estrena = _canco("Estrena")
    _art_track(estrena, publicat_fa=2)
    _foto(estrena, 0, {"art": 300, "clip": 80_000})

    assert _senyal(estrena) == 300


@pytest.mark.django_db
def test_the_other_lanes_of_a_premiere_keep_their_weekly_delta(cfg):
    estrena = _canco("Estrena")
    _art_track(estrena, publicat_fa=2)
    _foto(estrena, 7, {"clip": 1_000})
    _foto(estrena, 0, {"art": 300, "clip": 1_400})

    assert _senyal(estrena) == 700


# ── one video, one song ───────────────────────────────────────────────


def _edicio(original, nom, *, dies_despres):
    """Another release of the same song by the same artist, later."""
    data = original.data_llancament + datetime.timedelta(days=dies_despres)
    alb = Album.objects.create(
        artista=original.artista, nom=f"D {nom}", data_llancament=data
    )
    return Canco.objects.create(
        artista=original.artista,
        album=alb,
        nom=nom,
        data_llancament=data,
        verificada=True,
        activa=True,
    )


def test_a_video_shared_by_two_editions_counts_for_the_original_only(cfg):
    """A remix matched to the original's video used to chart next to it
    with the very same views (Siderland, 2026-12-14)."""
    original = _canco("Tutu")
    remix = _edicio(original, "Tutu (Remix)", dies_despres=10)
    for c in (original, remix):
        for data, v in ((FA_UNA_SETMANA, 1_000), (AVUI, 9_000)):
            SenyalYouTube.objects.create(
                canco=c,
                data=data,
                views=v,
                n_videos=1,
                views_per_video={"compartit": v},
                error=False,
            )
    top = calcular_top_territori("VAL")
    assert [r["canco_id"] for r in top] == [original.pk]


def test_an_edition_keeps_the_views_of_its_own_video(cfg):
    """Sharing one video does not silence the other lanes of a song."""
    original = _canco("Tutu")
    directe = _edicio(original, "Tutu (Directe)", dies_despres=10)
    for c, extra in ((original, {}), (directe, {"propi": (100, 4_100)})):
        for i, data in enumerate((FA_UNA_SETMANA, AVUI)):
            detall = {"compartit": (1_000, 9_000)[i]}
            detall.update({k: v[i] for k, v in extra.items()})
            SenyalYouTube.objects.create(
                canco=c,
                data=data,
                views=sum(detall.values()),
                n_videos=len(detall),
                views_per_video=detall,
                error=False,
            )
    plays = {r["canco_id"]: r["weekly_plays"] for r in calcular_top_territori("VAL")}
    assert plays[original.pk] == 8_000 and plays[directe.pk] == 4_000
