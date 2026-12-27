"""The maintenance routine's door: a token, one read, one narrow write."""

import pytest
from django.test import override_settings
from rest_framework.test import APIClient

from music.models import Album, Artista, Canco, VideoPerAparellar

TOKEN = "t0ken-de-prova"
AUTH = {"HTTP_AUTHORIZATION": f"Bearer {TOKEN}"}


def _canco(artista, n, segons):
    al = Album.objects.create(nom=f"A{n}", slug=f"a{n}", artista=artista)
    return Canco.objects.create(
        nom="Meteorit",
        slug=f"c{n}",
        artista=artista,
        album=al,
        deezer_id=n,
        durada_ms=segons * 1000,
    )


@pytest.mark.django_db
@override_settings(NEWSLETTER_ROUTINE_TOKEN=TOKEN)
def test_reads_the_doubts_and_settles_one_with_a_reason():
    a = Artista.objects.create(nom="Grup", slug="grup", aprovat=True)
    altre = Artista.objects.create(nom="Altre", slug="altre", aprovat=True)
    c1, c2 = _canco(a, 1, 214), _canco(a, 2, 484)
    forastera = _canco(altre, 3, 484)
    VideoPerAparellar.objects.create(
        video_id="vD", artista=a, titol="Meteorit", durada=484, motiu="dubte"
    )
    api = APIClient()
    assert api.get("/api/v1/manteniment-routine/brief/").status_code == 401
    assert api.post("/api/v1/manteniment-routine/video/", {}).status_code == 401

    b = api.get("/api/v1/manteniment-routine/brief/", **AUTH).json()
    assert {"videos_dubtosos", "crons_malalts", "xifres"} <= set(b)
    fila = b["videos_dubtosos"][0]
    assert fila["video_id"] == "vD"
    assert {c["pk"] for c in fila["cancons"]} == {c1.pk, c2.pk}

    url = "/api/v1/manteniment-routine/video/"
    sense_motiu = api.post(
        url, {"video_id": "vD", "canco": c2.pk}, format="json", **AUTH
    )
    assert sense_motiu.status_code == 400  # a decision nobody can audit
    d_altri = api.post(
        url,
        {"video_id": "vD", "canco": forastera.pk, "motiu": "x"},
        format="json",
        **AUTH,
    )
    assert d_altri.status_code == 400  # only this artist's songs
    ok = api.post(
        url,
        {
            "video_id": "vD",
            "canco": c2.pk,
            "motiu": "la durada és la de l'edició llarga",
        },
        format="json",
        **AUTH,
    )
    assert ok.status_code == 200
    c2.refresh_from_db()
    assert c2.youtube_video_id == "vD"
    assert (
        api.get("/api/v1/manteniment-routine/brief/", **AUTH).json()["videos_dubtosos"]
        == []
    )
    again = api.post(
        url, {"video_id": "vD", "canco": None, "motiu": "x"}, format="json", **AUTH
    )
    assert again.status_code == 404  # settled: not asked twice


@pytest.mark.django_db
@override_settings(NEWSLETTER_ROUTINE_TOKEN=TOKEN)
def test_the_report_is_mailed_to_staff_and_to_nobody_the_caller_names(mailoutbox):
    from comptes.models import Usuari

    Usuari.objects.create_user(
        username="cap", email="staff@example.org", password="x", is_staff=True
    )
    api, url = APIClient(), "/api/v1/manteniment-routine/part/"
    assert api.post(url, {"text": "hola"}, format="json").status_code == 401
    assert api.post(url, {"text": " "}, format="json", **AUTH).status_code == 400
    r = api.post(
        url,
        {"text": "Tot en ordre.", "to": "algu@fora.example"},
        format="json",
        **AUTH,
    )
    assert r.status_code == 200
    (m,) = mailoutbox
    assert m.to == ["staff@example.org"] and m.body == "Tot en ordre."
