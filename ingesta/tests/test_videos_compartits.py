"""A song may have several videos; a video belongs to one song."""

from __future__ import annotations

import datetime

import pytest
from rest_framework.test import APIClient

from ingesta.aparellament_youtube import tria_canco, tria_edicio_del_videoclip
from ingesta.videos_compartits import repara, videos_compartits
from music.models import Album, Artista, Canco, CancoYouTubeVideo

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
def test_repair_leaves_each_video_on_one_song_and_lists_the_doubts(artista):
    original = _canco(artista, "Amor Perdut", dies=30, video="vA")
    remix = _canco(artista, "Amor perdut (Remix)", dies=0, video="vA")
    d1 = _canco(artista, "Meteorit", segons=214, video="vD")
    d2 = _canco(artista, "Meteorit", segons=484, dies=40, video="vD")
    clip1 = _canco(artista, "Cançó", dies=0)
    clip2 = _canco(artista, "Cançó (Directe)", dies=10)
    for c in (clip1, clip2):
        CancoYouTubeVideo.objects.create(canco=c, video_id="vL", titol="Grup - Cançó")
    detalls = {
        "vA": {"title": "Amor perdut (Remix)", "durada": 200},
        "vD": {"title": "Meteorit", "durada": 415},  # fits neither edition
        "vL": {"title": "Grup - Cançó (Videoclip)", "durada": 210},
    }
    assert set(videos_compartits()) == {"vA", "vD", "vL"}

    sec = repara(detalls, aplica=False)
    assert set(videos_compartits()) == {"vA", "vD", "vL"}  # dry-run touches nothing
    assert [d["video_id"] for d in sec["dubtes"]] == ["vD"]

    repara(detalls, aplica=True)
    assert set(videos_compartits()) == {"vD"}  # only the doubt is left
    original.refresh_from_db()
    remix.refresh_from_db()
    assert remix.youtube_video_id == "vA" and original.youtube_video_id == ""
    assert original.youtube_cercat_at is None  # goes back to discovery
    assert list(CancoYouTubeVideo.objects.values_list("canco_id", flat=True)) == [
        clip1.pk
    ]


@pytest.mark.django_db
def test_staff_settles_a_doubt_with_one_click(artista, django_user_model, monkeypatch):
    from ingesta.clients import youtube as yt

    d1 = _canco(artista, "Meteorit", segons=214, video="vD")
    d2 = _canco(artista, "Meteorit", segons=484, dies=40, video="vD")
    monkeypatch.setattr(
        yt, "video_detalls", lambda ids: {"vD": {"title": "Meteorit", "durada": 415}}
    )
    api = APIClient()
    assert api.get("/api/v1/staff/videos-dubtosos/").status_code in (401, 403)
    api.force_authenticate(
        user=django_user_model.objects.create_user(
            username="s", email="s@example.com", password="x", is_staff=True
        )
    )
    fila = api.get("/api/v1/staff/videos-dubtosos/").json()["results"][0]
    assert fila["video_id"] == "vD" and len(fila["cancons"]) == 2
    r = api.post(
        "/api/v1/staff/videos-dubtosos/assignar/",
        {"video_id": "vD", "canco": d2.pk},
        format="json",
    )
    assert r.json() == {"ok": True, "perden": 1}
    d1.refresh_from_db()
    d2.refresh_from_db()
    assert (d1.youtube_video_id, d2.youtube_video_id) == ("", "vD")
    assert api.get("/api/v1/staff/videos-dubtosos/").json()["results"] == []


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
