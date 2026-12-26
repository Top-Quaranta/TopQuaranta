"""«Les 25 de hui»: the songs that can chart come first, a decision made
by hand counts towards the day, and nobody but staff gets in."""

import datetime

import pytest
from django.core import mail
from django.core.management import call_command
from rest_framework.test import APIClient

from music.models import Album, Artista, Canco


@pytest.fixture
def staff(django_user_model):
    return django_user_model.objects.create_user(
        username="s", email="s@example.com", password="x", is_staff=True
    )


def _canco(artista, n, **kw):
    al = Album.objects.create(nom=f"A{n}", slug=f"a{n}", artista=artista)
    return Canco.objects.create(
        nom=f"C{n}", slug=f"c{n}", artista=artista, album=al, deezer_id=n, **kw
    )


@pytest.mark.django_db
def test_order_progress_and_access(staff):
    a = Artista.objects.create(nom="Grup", slug="grup", aprovat=True)
    fora = Artista.objects.create(nom="Fora", slug="fora", aprovat=False)
    d = datetime.date(2026, 12, 1)
    vella = _canco(a, 1, data_llancament=d - datetime.timedelta(days=200))
    nova = _canco(a, 2, data_llancament=d)
    amb_video = _canco(
        a, 3, data_llancament=d - datetime.timedelta(days=300), youtube_video_id="abc"
    )
    _canco(a, 4, verificada=True)
    _canco(fora, 5)

    api = APIClient()
    assert api.get("/api/v1/staff/avui/").status_code in (401, 403)
    api.force_authenticate(user=staff)
    r = api.get("/api/v1/staff/avui/").json()
    assert r["cua"] == 3 and r["fetes"] == 0 and r["objectiu"] == 25
    assert [x["pk"] for x in r["results"]] == [amb_video.pk, nova.pk, vella.pk]
    assert "ml_classe" not in r["results"][0]  # blind on purpose

    api.post(
        "/api/v1/staff/cancons/accio/",
        {"action": "aprovar", "ids": [amb_video.pk]},
        format="json",
    )
    r = api.get("/api/v1/staff/avui/").json()
    assert r["fetes"] == 1 and r["cua"] == 2


@pytest.mark.django_db
def test_the_working_day_mail_goes_to_staff_only_when_there_is_work(staff):
    call_command("enviar_les_25", "--send")
    assert mail.outbox == []  # empty queue: silence
    a = Artista.objects.create(nom="Grup", slug="grup", aprovat=True)
    _canco(a, 1)
    call_command("enviar_les_25")
    assert mail.outbox == []  # dry-run by default
    call_command("enviar_les_25", "--send")
    assert [m.to for m in mail.outbox] == [["s@example.com"]]
    assert "/staff/avui" in mail.outbox[0].alternatives[0][0]


@pytest.mark.django_db
def test_the_mail_carries_the_videos_nobody_could_place(staff):
    """A doubt must reach staff: it used to wait in the panel unseen."""
    from music.models import VideoPerAparellar

    a = Artista.objects.create(nom="Grup", slug="grup", aprovat=True)
    VideoPerAparellar.objects.create(
        video_id="vD", artista=a, titol="Meteorit", motiu="diverses edicions possibles"
    )
    call_command("enviar_les_25", "--send")  # no songs pending, one doubt
    html = mail.outbox[0].alternatives[0][0]
    assert "Meteorit" in html and "/staff/videos-dubtosos" in html
