"""Deciding from the Spotify work list: a removal rejects, a listen
approves, and anything uncertain decides nothing."""

from __future__ import annotations

import pytest
import requests
from django.utils import timezone

from ingesta.decisions_spotify import decidir_des_de_la_llista
from music.models import Album, Artista, Canco, HistorialRevisio, SpotifyPlaylist


class Fals:
    def __init__(self, ara, escoltades, error=None):
        self.ara, self.escoltades, self.error = ara, escoltades, error

    def playlist_track_ids(self, _id):
        if self.error:
            raise self.error
        return list(self.ara)

    def recently_played(self, _after):
        return {sid: "2026-12-26T15:00:00Z" for sid in self.escoltades}


@pytest.fixture
def llista(db):
    a = Artista.objects.create(nom="Grup", slug="grup", aprovat=True)
    cs = []
    for n in range(1, 7):
        al = Album.objects.create(nom=f"A{n}", slug=f"a{n}", artista=a)
        cs.append(
            Canco.objects.create(
                nom=f"C{n}", slug=f"c{n}", artista=a, album=al, deezer_id=n
            )
        )
    pl = SpotifyPlaylist.objects.create(
        codi="feina",
        kind=SpotifyPlaylist.KIND_NOVETATS_PER_VERIFICAR,
        spotify_playlist_id="pl",
        last_sync_at=timezone.now(),
        ultim_contingut=[[c.pk, f"s{c.pk}"] for c in cs],
    )
    return pl, cs


def _estat(c):
    c.refresh_from_db()
    return "aprovada" if c.verificada else "pendent" if c.activa else "rebutjada"


@pytest.mark.django_db
def test_listened_approves_removed_rejects_and_what_follows_waits(llista):
    pl, (escoltada, treta, intacta, ja_decidida, *_) = llista
    ja_decidida.verificada = True
    ja_decidida.save(update_fields=["verificada"])
    ara = [sid for pk, sid in pl.ultim_contingut if pk != treta.pk]
    client = Fals(ara=ara, escoltades=[f"s{escoltada.pk}", f"s{treta.pk}"])
    # `treta` was played and then removed: the removal wins
    assert decidir_des_de_la_llista(client, pl) == {
        "aprovades": 1,
        "rebutjades": 1,
        "saltades": 0,
    }
    assert [_estat(c) for c in (escoltada, treta, intacta, ja_decidida)] == [
        "aprovada",
        "rebutjada",
        "pendent",  # after the last listened one: not reached yet
        "aprovada",
    ]
    # decisions made by a person: they feed training like any other
    assert set(HistorialRevisio.objects.values_list("motiu", flat=True)) == {
        "ok",
        "desvincular_canco",
    }


@pytest.mark.django_db
def test_a_song_skipped_between_listened_ones_is_rejected(llista):
    """Spotify logs no trace of a skip, so it is read from position:
    unplayed, still there, and between two played songs."""
    pl, cs = llista
    tot = [sid for _, sid in pl.ultim_contingut]
    client = Fals(ara=tot, escoltades=[f"s{cs[1].pk}", f"s{cs[4].pk}"])
    res = decidir_des_de_la_llista(client, pl)
    assert res == {"aprovades": 2, "rebutjades": 2, "saltades": 2}
    assert [_estat(c) for c in cs] == [
        "pendent",  # above the first listened one: they started at song 2
        "aprovada",
        "rebutjada",
        "rebutjada",
        "aprovada",
        "pendent",  # below the last listened one
    ]


@pytest.mark.django_db
def test_mid_session_the_top_of_the_list_counts_as_gone_through(llista):
    """After a sync in the middle of a session the songs they skipped sit
    at the top with nothing listened above them: still skipped."""
    pl, cs = llista
    pl.darrera_escolta_at = timezone.now()
    pl.save(update_fields=["darrera_escolta_at"])
    tot = [sid for _, sid in pl.ultim_contingut]
    client = Fals(ara=tot, escoltades=[f"s{cs[2].pk}"])
    assert decidir_des_de_la_llista(client, pl)["saltades"] == 2
    assert [_estat(c) for c in cs[:4]] == [
        "rebutjada",
        "rebutjada",
        "aprovada",
        "pendent",
    ]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "client",
    [
        Fals(ara=[], escoltades=[]),  # an emptied playlist rejects nothing
        Fals(ara=["x"], escoltades=[], error=requests.HTTPError("403")),  # no scope
    ],
)
def test_nothing_is_decided_when_the_reading_cannot_be_trusted(llista, client):
    pl, cs = llista
    assert decidir_des_de_la_llista(client, pl) is None
    assert {_estat(c) for c in cs} == {"pendent"}


@pytest.mark.django_db
def test_without_a_previous_push_there_is_nothing_to_compare(llista):
    pl, cs = llista
    pl.ultim_contingut = []
    pl.save(update_fields=["ultim_contingut"])
    assert decidir_des_de_la_llista(Fals(ara=["s1"], escoltades=["s1"]), pl) is None
    assert {_estat(c) for c in cs} == {"pendent"}


def test_playlist_reading_uses_the_items_endpoint_and_both_entry_shapes():
    """Spotify answers 403 on /tracks for this app; /items carries each
    entry under `item` (older responses under `track`)."""
    from unittest import mock

    from ingesta.clients.spotify import UserSpotifyClient

    c = UserSpotifyClient(auth=None, throttle_s=0)
    resposta = mock.Mock()
    resposta.json.return_value = {
        "items": [{"item": {"id": "a"}}, {"track": {"id": "b"}}, {"item": None}],
        "next": None,
    }
    with mock.patch.object(c, "_request", return_value=resposta) as req:
        assert c.playlist_track_ids("pl") == ["a", "b"]
    assert req.call_args.args[1] == "/playlists/pl/items"
