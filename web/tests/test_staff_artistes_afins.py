"""The «artistes afins» view shows who has engaged with us, and only them."""

from __future__ import annotations

import datetime

import pytest
from django.utils import timezone
from rest_framework.test import APIClient

from comptes.models import UserArtista
from music.models import Artista
from social.models import InvitacioColaboracioIG, SenyalDM

URL = "/api/v1/staff/artistes/afins/"


def _invita(artista, media, estat):
    InvitacioColaboracioIG.objects.create(
        artista=artista,
        username_snapshot="x",
        ig_media_id=media,
        tipus_publicacio="top",
        data_invitacio=timezone.now() - datetime.timedelta(days=10),
        estat=estat,
    )


@pytest.mark.django_db
def test_nomes_ixen_els_que_han_respost_i_el_mes_afi_va_primer(django_user_model):
    staff = django_user_model.objects.create_user(
        username="s", email="s@example.com", password="x", is_staff=True
    )
    accepta = Artista.objects.create(nom="Accepta", slug="accepta", aprovat=True)
    gestionat = Artista.objects.create(nom="Gestionat", slug="gestionat", aprovat=True)
    callat = Artista.objects.create(nom="Callat", slug="callat", aprovat=True)
    _invita(accepta, "m1", InvitacioColaboracioIG.ESTAT_ACCEPTADA)
    _invita(accepta, "m2", InvitacioColaboracioIG.ESTAT_CADUCADA)
    _invita(callat, "m3", InvitacioColaboracioIG.ESTAT_CADUCADA)
    UserArtista.objects.create(
        usuari=staff, artista=gestionat, estat=UserArtista.ESTAT_APROVAT
    )

    c = APIClient()
    c.force_authenticate(user=staff)
    files = c.get(URL).json()["results"]

    assert [f["nom"] for f in files] == ["Accepta", "Gestionat"]
    assert files[0]["collabs_acceptades"] == 1
    assert files[0]["collabs_convidades"] == 2
    assert files[1]["te_gestor"] is True
    # the personal link is offered only where nobody manages the profile
    assert (
        "/any/" in files[0]["enllac_reclama"]
        and "reclama=" in files[0]["enllac_reclama"]
    )
    assert files[1]["enllac_reclama"] is None


@pytest.mark.django_db
def test_qui_ens_escriu_o_ens_menciona_tambe_es_afi(django_user_model):
    staff = django_user_model.objects.create_user(
        username="s", email="s@example.com", password="x", is_staff=True
    )
    a = Artista.objects.create(nom="Escriu", slug="escriu", aprovat=True)
    avui = timezone.localdate()
    SenyalDM.objects.create(artista=a, data=avui, missatges=3, mencions=2)
    SenyalDM.objects.create(
        artista=a,
        data=avui - datetime.timedelta(days=40),
        missatges=1,
        reaccions=1,
    )

    c = APIClient()
    c.force_authenticate(user=staff)
    (fila,) = c.get(URL).json()["results"]

    assert (fila["dm_missatges"], fila["dm_mencions"], fila["dm_reaccions"]) == (
        4,
        2,
        1,
    )
    assert fila["ultima_interaccio"] == avui.isoformat()


@pytest.mark.django_db
def test_una_mencio_recent_passa_davant_de_moltes_de_velles(django_user_model):
    """Closeness fades: who shared us last week is closer than who did
    it more often two years ago."""
    staff = django_user_model.objects.create_user(
        username="s", email="s@example.com", password="x", is_staff=True
    )
    avui = timezone.localdate()
    antic = Artista.objects.create(nom="Antic", slug="antic", aprovat=True)
    recent = Artista.objects.create(nom="Recent", slug="recent", aprovat=True)
    SenyalDM.objects.create(
        artista=antic, data=avui - datetime.timedelta(days=730), mencions=4
    )
    SenyalDM.objects.create(
        artista=recent, data=avui - datetime.timedelta(days=5), mencions=1
    )

    c = APIClient()
    c.force_authenticate(user=staff)
    files = c.get(URL).json()["results"]

    assert [f["nom"] for f in files] == ["Recent", "Antic"]
    assert files[0]["proximitat"] > files[1]["proximitat"] > 0


@pytest.mark.django_db
def test_no_es_public():
    assert APIClient().get(URL).status_code in (401, 403)


@pytest.mark.django_db
def test_un_magrada_tambe_compta_pero_menys_que_un_comentari(django_user_model):
    staff = django_user_model.objects.create_user(
        username="s", email="s@example.com", password="x", is_staff=True
    )
    avui = timezone.localdate()
    agrada = Artista.objects.create(nom="Agrada", slug="agrada", aprovat=True)
    comenta = Artista.objects.create(nom="Comenta", slug="comenta", aprovat=True)
    SenyalDM.objects.create(artista=agrada, data=avui, likes=1)
    SenyalDM.objects.create(artista=comenta, data=avui, comentaris=1)

    c = APIClient()
    c.force_authenticate(user=staff)
    files = c.get(URL).json()["results"]

    assert [f["nom"] for f in files] == ["Comenta", "Agrada"]
    assert files[1]["likes"] == 1 and files[1]["proximitat"] > 0
