"""Claiming an artist in one step, and the public year page.

# Spec: docs/architecture/web.md
"""

from __future__ import annotations

import datetime

import pytest
from django.core import mail
from rest_framework.test import APIClient

from comptes.models import UserArtista, Usuari
from music.models import Album, Artista, Canco
from ranking.models import TopSetmanal
from web.api.compte_views.reclama import token_reclama

REG = {
    "password1": "Una-clau-ben-llarga-2026",
    "password2": "Una-clau-ben-llarga-2026",
    "accepta_termes": True,
    "edat_min": True,
}


@pytest.fixture
def artista(db):
    return Artista.objects.create(nom="Puja Amunt", slug="puja-amunt", aprovat=True)


def _registra(email, **extra):
    return APIClient().post(
        "/api/v1/auth/register/", {**REG, "email": email, **extra}, format="json"
    )


@pytest.mark.django_db
def test_personal_link_makes_the_new_user_a_verified_manager(artista):
    Usuari.objects.create(
        username="s", email="staff@example.com", is_staff=True, is_active=True
    )
    mail.outbox.clear()
    assert _registra("a@example.com", reclama=token_reclama(artista)).status_code == 201
    ua = UserArtista.objects.get(usuari__email="a@example.com", artista=artista)
    assert ua.verificat and ua.estat == UserArtista.ESTAT_APROVAT
    # staff are told it is done, not asked to review it
    avis = next(m for m in mail.outbox if "Puja Amunt" in m.subject)
    assert "nou gestor" in avis.subject and "sol·licitud" not in avis.subject
    # and the public page says the artist looks after it
    assert APIClient().get(f"/api/v1/artistes/{artista.slug}/").json()["gestionat"]


@pytest.mark.django_db
def test_personal_link_needs_no_password_and_carries_the_bio(artista):
    """With the link, an email is enough; without it, a password is still
    required. The bio fills an empty field only."""
    c = APIClient()
    base = {"accepta_termes": True, "edat_min": True}
    sense = c.post(
        "/api/v1/auth/register/", {**base, "email": "x@example.com"}, format="json"
    )
    assert sense.status_code == 400
    amb = c.post(
        "/api/v1/auth/register/",
        {
            **base,
            "email": "a@example.com",
            "reclama": token_reclama(artista),
            "bio": "Som de Sueca.",
        },
        format="json",
    )
    assert amb.status_code == 201
    assert UserArtista.objects.get(usuari__email="a@example.com").verificat
    artista.refresh_from_db()
    assert artista.bio == "Som de Sueca."
    # a second person with the forwarded link does not rewrite it
    c.post(
        "/api/v1/auth/register/",
        {
            **base,
            "email": "b@example.com",
            "reclama": token_reclama(artista),
            "bio": "Altra",
        },
        format="json",
    )
    artista.refresh_from_db()
    assert artista.bio == "Som de Sueca."


@pytest.mark.django_db
def test_anyone_can_ask_for_a_new_password_link_but_staff_cannot(artista):
    Usuari.objects.create(username="u", email="u@example.com", is_active=True)
    Usuari.objects.create(
        username="s", email="s@example.com", is_active=True, is_staff=True
    )
    mail.outbox.clear()
    for e in ("u@example.com", "s@example.com", "ningu@example.com"):
        r = APIClient().post("/api/v1/auth/nova-clau/", {"email": e}, format="json")
        assert r.status_code == 200  # same answer for all three
    assert [m.to for m in mail.outbox] == [["u@example.com"]]
    assert "/compte/nova-clau/" in mail.outbox[0].body


@pytest.mark.django_db
def test_a_reused_link_never_adds_a_second_manager_on_its_own(artista):
    _registra("a@example.com", reclama=token_reclama(artista))
    _registra("b@example.com", reclama=token_reclama(artista))
    segon = UserArtista.objects.get(usuari__email="b@example.com")
    assert not segon.verificat and segon.estat == UserArtista.ESTAT_PENDENT


@pytest.mark.django_db
def test_the_artist_page_button_opens_a_pending_request_and_tells_staff(artista):
    Usuari.objects.create(
        username="s", email="staff@example.com", is_staff=True, is_active=True
    )
    mail.outbox.clear()
    _registra("c@example.com", artista=artista.slug)
    ua = UserArtista.objects.get(usuari__email="c@example.com")
    assert not ua.verificat and ua.estat == UserArtista.ESTAT_PENDENT
    assert any("staff@example.com" in m.to for m in mail.outbox)


@pytest.mark.django_db
def test_a_forged_or_foreign_token_claims_nothing(artista):
    _registra("d@example.com", reclama="no-es-un-token")
    assert not UserArtista.objects.exists()
    r = APIClient().get("/api/v1/reclama/", {"token": "no-es-un-token"})
    assert r.json() == {"valid": False}


@pytest.mark.django_db
def test_logged_in_user_claims_with_the_link(artista):
    u = Usuari.objects.create(username="e", email="e@example.com", is_active=True)
    c = APIClient()
    c.force_authenticate(u)
    r = c.post(
        "/api/v1/compte/reclama/", {"token": token_reclama(artista)}, format="json"
    )
    assert r.status_code == 200 and r.json()["estat"] == "aprovat"


@pytest.mark.django_db
def test_year_page_reports_the_charts_and_what_the_profile_lacks(artista):
    al = Album.objects.create(nom="Disc", slug="disc", artista=artista)
    c = Canco.objects.create(
        nom="Cançó", slug="canco", artista=artista, album=al, verificada=True
    )
    Canco.objects.create(nom="Pendent", slug="pendent", artista=artista, album=al)
    TopSetmanal.objects.create(
        territori="VAL",
        setmana=datetime.date(2026, 6, 8),
        posicio=3,
        score_setmanal=1,
        canco=c,
    )
    d = APIClient().get(f"/api/v1/artistes/{artista.slug}/any/2026/").json()
    assert d["resum"]["millor_posicio"] == 3
    assert d["resum"]["millor_top"] == "top del País Valencià"
    assert any("pendent" in f for f in d["falta"]) and not d["te_gestor"]
    buit = APIClient().get(f"/api/v1/artistes/{artista.slug}/any/2025/").json()
    assert buit["resum"] is None


@pytest.mark.django_db
def test_year_page_streak_months_and_views_count_each_week_once(artista):
    al = Album.objects.create(nom="Disc", slug="disc", artista=artista)
    c = Canco.objects.create(
        nom="Cançó", slug="canco", artista=artista, album=al, verificada=True
    )
    dl = datetime.date(2026, 6, 1)
    # Three weeks in a row, a gap, then one more; one week is in two tops.
    for i, pos in ((0, 9), (1, 4), (2, 12), (5, 30)):
        TopSetmanal.objects.create(
            territori="VAL",
            setmana=dl + datetime.timedelta(weeks=i),
            posicio=pos,
            score_setmanal=1,
            weekly_plays=100,
            canco=c,
        )
    TopSetmanal.objects.create(
        territori="PPCC",
        setmana=dl,
        posicio=20,
        score_setmanal=1,
        weekly_plays=100,
        canco=c,
    )
    r = APIClient().get(f"/api/v1/artistes/{artista.slug}/any/2026/").json()["resum"]
    assert r["setmanes"] == 4 and r["ratxa"]["setmanes"] == 3
    assert r["visualitzacions"] == 400  # not 500: the shared week counts once
    juny = next(m for m in r["mesos"] if m["mes"] == "juny")
    assert juny["setmanes"] == 3 and juny["millor_posicio"] == 4
    assert r["top10"] == 2 and r["entre_artistes"] == {"lloc": 1, "de": 1}


@pytest.mark.django_db
def test_year_charts_know_which_album_led_each_week(artista):
    """Each week carries the album of the song that got the best place, so
    the charts can tell records apart; the album with more weeks is 0."""
    vell = Album.objects.create(nom="Vell", slug="vell", artista=artista)
    nou = Album.objects.create(nom="Nou", slug="nou", artista=artista)
    cv = Canco.objects.create(nom="A", slug="a", artista=artista, album=vell)
    cn = Canco.objects.create(nom="B", slug="b", artista=artista, album=nou)
    dl = datetime.date(2026, 6, 1)
    files = [(0, cv, 5), (1, cn, 9), (2, cn, 9), (2, cv, 30)]
    for i, c, pos in files:
        TopSetmanal.objects.create(
            territori="VAL",
            setmana=dl + datetime.timedelta(weeks=i),
            posicio=pos,
            score_setmanal=1,
            canco=c,
        )
    r = APIClient().get(f"/api/v1/artistes/{artista.slug}/any/2026/").json()["resum"]
    assert [a["nom"] for a in r["albums"]] == ["Nou", "Vell"]
    assert [p["album"] for p in r["linia"]] == [1, 0, 0]
    # the line chart gets each song's path, per top, with gaps left out
    ev = r["evolucio"]
    assert len(ev["setmanes"]) == 3 and [t["codi"] for t in ev["tops"]] == ["VAL"]
    per_nom = {c["nom"]: c["punts"] for c in ev["tops"][0]["cancons"]}
    assert per_nom == {"A": [[0, 5], [2, 30]], "B": [[1, 9], [2, 9]]}
    assert (
        APIClient()
        .get(f"/api/v1/artistes/{artista.slug}/any/2026/imatge/2.jpg")
        .status_code
        == 200
    )


@pytest.mark.django_db
def test_share_cards_are_painted_story_sized_jpegs(artista):
    import io

    from PIL import Image, ImageStat

    al = Album.objects.create(nom="Disc", slug="disc", artista=artista)
    c = Canco.objects.create(
        nom="Cançó", slug="canco", artista=artista, album=al, verificada=True
    )
    for i in range(6):
        TopSetmanal.objects.create(
            territori="VAL",
            setmana=datetime.date(2026, 6, 1) + datetime.timedelta(weeks=i),
            posicio=1 + i * 3,
            score_setmanal=1,
            canco=c,
        )
    for n in (1, 2):
        r = APIClient().get(f"/api/v1/artistes/{artista.slug}/any/2026/imatge/{n}.jpg")
        assert r.status_code == 200 and r["Content-Type"] == "image/jpeg"
        img = Image.open(io.BytesIO(r.content))
        assert img.size == (1080, 1920)
        # A builder that returned early would give a flat background.
        assert ImageStat.Stat(img.convert("L")).stddev[0] >= 10
    assert (
        APIClient()
        .get(f"/api/v1/artistes/{artista.slug}/any/2025/imatge/1.jpg")
        .status_code
        == 404
    )
