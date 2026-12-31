"""A homonym on a shared Deezer profile is rejected alone only on staff's
own evidence, never for an artist's own songs, and it can be undone."""

from __future__ import annotations

import pytest
from rest_framework.test import APIClient

from music.constants import MOTIU_AUTO_ALTRE_ARTISTA
from music.ml import maybe_auto_decide
from music.models import (
    Album,
    Artista,
    ArtistaDeezer,
    Canco,
    HistorialRevisio,
    SpotifyMetadata,
)
from music.services import aprovar_canco, rebutjar_canco

NOSTRE, HOMONIM = "sp-nostre", "sp-homonim"


@pytest.fixture
def artista(db):
    a = Artista.objects.create(nom="Crim", slug="crim", aprovat=True)
    ArtistaDeezer.objects.create(artista=a, deezer_id=347962, principal=True)
    return a


def _canco(artista, n, de, tambe=()):
    album = Album.objects.create(nom=f"A{n}", slug=f"a{n}", artista=artista)
    c = Canco.objects.create(
        nom=f"C{n}",
        slug=f"c{n}",
        artista=artista,
        album=album,
        deezer_id=n,
        isrc=f"ES00000000{n:02d}",
    )
    SpotifyMetadata.objects.create(
        canco=c, spotify_artist_id=de, spotify_artist_ids=[de, *tambe]
    )
    return c


def _rebutja(artista, de, quantes, des_de):
    for n in range(des_de, des_de + quantes):
        rebutjar_canco(_canco(artista, n, de), "desvincular_canco")


@pytest.mark.django_db
def test_the_third_hand_rejection_makes_the_next_one_automatic(artista):
    aprovar_canco(_canco(artista, 1, NOSTRE))
    _rebutja(artista, HOMONIM, 2, des_de=10)
    encara_no = _canco(artista, 20, HOMONIM)
    assert maybe_auto_decide(encara_no) is None

    _rebutja(artista, HOMONIM, 1, des_de=12)
    nova = _canco(artista, 21, HOMONIM)
    assert maybe_auto_decide(nova) == "rebutjada"
    nova.refresh_from_db()
    assert not nova.activa and not nova.verificada
    assert HistorialRevisio.objects.get(canco_isrc=nova.isrc).motiu == (
        MOTIU_AUTO_ALTRE_ARTISTA
    )
    # ours, and a featuring where ours is one of the artists, stay
    assert maybe_auto_decide(_canco(artista, 22, NOSTRE)) is None
    assert maybe_auto_decide(_canco(artista, 23, HOMONIM, tambe=[NOSTRE])) is None


@pytest.mark.django_db
def test_an_artist_who_mostly_sings_in_another_language_is_left_alone(artista):
    # No other approved Spotify artist on the profile: nothing says these
    # rejections were a homonym rather than the language.
    _rebutja(artista, NOSTRE, 5, des_de=10)
    assert maybe_auto_decide(_canco(artista, 20, NOSTRE)) is None
    # Even with a collaborator's approval around, ours has approvals too.
    aprovar_canco(_canco(artista, 30, "sp-amic"))
    aprovar_canco(_canco(artista, 31, NOSTRE))
    assert maybe_auto_decide(_canco(artista, 21, NOSTRE)) is None


@pytest.mark.django_db
def test_automatic_rejections_are_not_evidence_and_undo_settles_it(
    artista, django_user_model
):
    aprovar_canco(_canco(artista, 1, NOSTRE))
    _rebutja(artista, HOMONIM, 3, des_de=10)
    primera = _canco(artista, 20, HOMONIM)
    assert maybe_auto_decide(primera) == "rebutjada"

    # Staff says the three were a mistake of theirs too: with them
    # reconsidered, the automatic row alone must not keep the rule alive.
    HistorialRevisio.objects.filter(motiu="desvincular_canco").update(
        reconsiderada=True
    )
    assert maybe_auto_decide(_canco(artista, 21, HOMONIM)) is None

    HistorialRevisio.objects.filter(motiu="desvincular_canco").update(
        reconsiderada=False
    )
    staff = django_user_model.objects.create_user(
        username="s", email="s@example.com", password="x", is_staff=True
    )
    api = APIClient()
    api.force_authenticate(user=staff)
    fila = api.get("/api/v1/staff/rebutjos-automatics/").json()["results"][0]
    assert fila["altre_artista"] is True
    assert api.post(f"/api/v1/staff/rebutjos-automatics/{fila['pk']}/desfer/").json()[
        "aprovada"
    ]
    primera.refresh_from_db()
    assert primera.verificada and primera.activa
    # That approval makes the Spotify artist ours: never rejected alone again.
    assert maybe_auto_decide(_canco(artista, 22, HOMONIM)) is None
