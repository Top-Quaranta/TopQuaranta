"""A song may have several videos; a video belongs to one song."""

from __future__ import annotations

import datetime

import pytest
from rest_framework.test import APIClient

from ingesta.aparellament_youtube import (
    NO_ES_NOSTRE,
    tria_canco,
    tria_edicio_del_videoclip,
)
from ingesta.videos_compartits import assigna, creuats
from music.models import Album, Artista, Canco, CancoYouTubeVideo, VideoPerAparellar

D = datetime.date(2026, 1, 10)


@pytest.fixture
def artista(db):
    return Artista.objects.create(nom="Grup", slug="grup", aprovat=True)


def _canco(artista, nom, *, segons=200, dies=0, video=""):
    n = Canco.objects.count() + 1
    al = Album.objects.create(nom=f"A{n}", slug=f"a{n}", artista=artista)
    return Canco.objects.create(
        nom=nom,
        slug=f"c{n}",
        artista=artista,
        album=al,
        deezer_id=n,
        durada_ms=segons * 1000,
        data_llancament=D + datetime.timedelta(days=dies),
        youtube_video_id=video,
        verificada=True,
    )


@pytest.mark.django_db
def test_the_videos_own_title_says_which_edition_it_is(artista):
    original = _canco(artista, "Amor Perdut", dies=30)
    remix = _canco(artista, "Amor perdut (Remix)", dies=0)  # released first
    cs = [original, remix]
    assert tria_canco("Amor perdut (Remix)", 200, cs)[0] == remix
    assert tria_canco("Amor perdut", 200, cs)[0] == original
    # a decorated title of the only song under that base title is that song
    assert tria_canco("Amor perdut (feat. Algú)", 200, [original])[0] == original
    # …unless its length says it is another recording we do not hold
    assert tria_canco("Amor perdut (Remix)", 420, [original])[0] is None


@pytest.mark.django_db
def test_same_title_is_settled_by_length_then_by_first_release(artista):
    curta = _canco(artista, "Marxa", segons=149, dies=0)
    llarga = _canco(artista, "Marxa", segons=192, dies=40)
    assert tria_canco("Marxa", 193, [curta, llarga]) == (llarga, "durada")
    assert tria_canco("Marxa", None, [curta, llarga])[0] is None  # cannot tell yet
    # the same recording released twice: the first release keeps it
    senzill = _canco(artista, "Suerte", segons=149, dies=0)
    disc = _canco(artista, "Suerte", segons=149, dies=60)
    assert tria_canco("Suerte", 149, [disc, senzill])[0] == senzill
    # same title, lengths that fit nothing: a doubt, not a guess
    assert tria_canco("Marxa", 300, [curta, llarga])[0] is None


@pytest.mark.django_db
def test_a_videoclip_goes_to_the_edition_it_names_else_to_the_first(artista):
    original = _canco(artista, "Tutu Turú", dies=0)
    amb = _canco(artista, "Tutu Turú (con Paula Koops)", dies=90)
    cs = [amb, original]
    assert (
        tria_edicio_del_videoclip("Grup - Tutu Turú (Videoclip Oficial)", cs)
        == original
    )
    assert tria_edicio_del_videoclip("Tutu Turú (con Paula Koops) [Lyric]", cs) == amb
    assert tria_edicio_del_videoclip("Res a veure", []) is None


@pytest.mark.django_db
def test_the_album_youtube_names_breaks_a_tie_or_says_it_is_not_ours(artista):
    senzill = _canco(artista, "Ala de Corb", segons=0, dies=0)
    disc = _canco(artista, "Ala de Corb", segons=0, dies=7)
    disc.album.nom = "Obrint el Taüt"
    disc.album.save(update_fields=["nom"])
    cs = [senzill, disc]
    assert tria_canco("Ala De Corb", 350, cs, "Obrint El Taüt") == (disc, "àlbum")
    # a record none of the editions is on: an answer, not a doubt
    canco, com = tria_canco("Ala De Corb", 350, cs, "Un altre disc")
    assert canco is None and com in NO_ES_NOSTRE
    # no album and nothing to go by: a real doubt
    canco, com = tria_canco("Ala De Corb", 350, cs)
    assert canco is None and com not in NO_ES_NOSTRE


@pytest.mark.django_db
def test_the_database_refuses_a_video_on_two_songs(artista):
    from django.db import IntegrityError, transaction

    a = _canco(artista, "Una", video="v1")
    b = _canco(artista, "Dues")
    with pytest.raises(IntegrityError), transaction.atomic():
        Canco.objects.filter(pk=b.pk).update(youtube_video_id="v1")
    CancoYouTubeVideo.objects.create(canco=a, video_id="clip")
    with pytest.raises(IntegrityError), transaction.atomic():
        CancoYouTubeVideo.objects.create(canco=b, video_id="clip")
    # songs without a video are as many as needed
    assert Canco.objects.filter(youtube_video_id="").count() >= 1
    _canco(artista, "Tres")


@pytest.mark.django_db
def test_discovery_writes_the_doubt_down_and_staff_settles_it(
    artista, django_user_model, monkeypatch
):
    from ingesta.clients import youtube as yt
    from ingesta.management.commands.descobrir_youtube import Command

    d1 = _canco(artista, "Meteorit", segons=214)
    d2 = _canco(artista, "Meteorit", segons=484, dies=40)
    monkeypatch.setattr(
        yt,
        "video_detalls",
        lambda ids: {"vD": {"title": "Meteorit", "durada": 415, "album": ""}},
    )
    videos = [{"video_id": "vD", "title": "Meteorit"}]
    assert Command()._aparella(artista, videos) == 0
    dubte = VideoPerAparellar.objects.get(video_id="vD")
    assert dubte.resolt_at is None and dubte.durada == 415
    # asked once: the next run neither matches it nor asks again
    assert Command()._aparella(artista, videos) == 0
    assert VideoPerAparellar.objects.count() == 1

    api = APIClient()
    assert api.get("/api/v1/staff/videos-dubtosos/").status_code in (401, 403)
    api.force_authenticate(
        user=django_user_model.objects.create_user(
            username="s", email="s@example.com", password="x", is_staff=True
        )
    )
    fila = api.get("/api/v1/staff/videos-dubtosos/").json()["results"][0]
    assert fila["video_id"] == "vD"
    assert {c["pk"] for c in fila["cancons"]} == {d1.pk, d2.pk}
    r = api.post(
        "/api/v1/staff/videos-dubtosos/assignar/",
        {"video_id": "vD", "canco": d2.pk},
        format="json",
    )
    assert r.status_code == 200
    d1.refresh_from_db()
    d2.refresh_from_db()
    assert (d1.youtube_video_id, d2.youtube_video_id) == ("", "vD")
    assert api.get("/api/v1/staff/videos-dubtosos/").json()["results"] == []


@pytest.mark.django_db
def test_a_video_of_none_of_our_songs_is_settled_as_such(artista, monkeypatch):
    from ingesta.clients import youtube as yt
    from ingesta.management.commands.descobrir_youtube import Command

    _canco(artista, "Punxes", segons=199)
    _canco(artista, "Punxes", segons=133, dies=30)
    monkeypatch.setattr(
        yt,
        "video_detalls",
        lambda ids: {"vJ": {"title": "Punxes", "durada": 165, "album": "Jam 2024"}},
    )
    assert Command()._aparella(artista, [{"video_id": "vJ", "title": "Punxes"}]) == 0
    # YouTube names a record we do not hold: nothing for anyone to look at
    assert VideoPerAparellar.objects.count() == 0
    assert not Canco.objects.exclude(youtube_video_id="").exists()


@pytest.mark.django_db
def test_an_art_track_that_is_another_songs_lane_is_listed_and_settled(artista):
    """The one sharing a constraint cannot see."""
    a = _canco(artista, "Cançó", video="vX")
    b = _canco(artista, "Cançó (Directe)")
    CancoYouTubeVideo.objects.create(canco=b, video_id="vX")
    assert list(creuats()) == ["vX"]
    assigna("vX", a)
    assert creuats() == {} and not CancoYouTubeVideo.objects.exists()


@pytest.mark.django_db
def test_discovery_never_gives_a_video_to_two_songs(artista):
    """The bug itself: «X» and «X (Remix)» both took the first video."""
    from ingesta.management.commands.descobrir_youtube import Command

    original = _canco(artista, "Amor Perdut", dies=30)
    remix = _canco(artista, "Amor perdut (Remix)", dies=0)
    videos = [
        {"video_id": "vR", "title": "Amor perdut (Remix)"},
        {"video_id": "vO", "title": "Amor perdut"},
    ]
    assert Command()._aparella(artista, videos) == 2
    original.refresh_from_db()
    remix.refresh_from_db()
    assert (original.youtube_video_id, remix.youtube_video_id) == ("vO", "vR")
    # a third song appears later: the taken videos are not handed out again
    directe = _canco(artista, "Amor perdut (Directe)", dies=50)
    assert Command()._aparella(artista, videos) == 0
    directe.refresh_from_db()
    assert directe.youtube_video_id == ""
