"""Service mails about an artist: who gets which, and never twice.

# Spec: docs/architecture/comptes.md
"""

from __future__ import annotations

import datetime

import pytest
from django.core import mail
from django.core.management import call_command
from django.utils import timezone

from comptes.models import PerfilUsuari, PropostaArtista, UserArtista, Usuari
from music.models import Album, Artista, Canco, HistorialRevisio
from ranking.models import TopSetmanal
from social.models import InvitacioColaboracioIG

SETMANA = datetime.date(2026, 6, 8)  # a Monday


def _user(nom: str) -> Usuari:
    u = Usuari.objects.create(username=nom, email=f"{nom}@example.com")
    PerfilUsuari.objects.update_or_create(usuari=u, defaults={"vol_avis_top": True})
    return u


def _gestor(u: Usuari, a: Artista) -> UserArtista:
    return UserArtista.objects.create(
        usuari=u, artista=a, verificat=True, estat="aprovat"
    )


def _proposta(u: Usuari, a: Artista) -> None:
    PropostaArtista.objects.create(
        usuari=u,
        nom=a.nom,
        justificacio="x",
        deezer_ids=[1],
        localitzacions=[{"manual": "x"}],
        estat=PropostaArtista.ESTAT_APROVAT,
        artista_creat=a,
    )


@pytest.fixture
def artista(db):
    a = Artista.objects.create(
        nom="Puja Amunt",
        slug="puja-amunt",
        aprovat=True,
        instagram_url="https://www.instagram.com/pujaamunt",
        imatge_url="https://example.com/a.jpg",
        bio="Bio.",
    )
    al = Album.objects.create(nom="Disc", slug="disc", artista=a)
    c = Canco.objects.create(
        nom="Cançó Nova", slug="canco-nova", artista=a, album=al, verificada=True
    )
    return a, c


def _send_top():
    mail.outbox.clear()
    call_command("enviar_avisos_top", setmana=SETMANA.isoformat(), send=True)
    return {m.to[0]: m for m in mail.outbox}


@pytest.mark.django_db
def test_a_proposer_who_also_manages_the_artist_gets_one_mail_not_two(artista):
    a, c = artista
    TopSetmanal.objects.create(
        territori="PPCC", setmana=SETMANA, posicio=7, score_setmanal=1, canco=c
    )
    tots_dos, nomes_proposant = _user("totsdos"), _user("proposant")
    _gestor(tots_dos, a)
    _proposta(tots_dos, a)
    _proposta(nomes_proposant, a)

    rebuts = _send_top()
    assert len(mail.outbox) == 2
    assert "al top d'aquesta setmana" in rebuts["totsdos@example.com"].subject
    assert "que vas proposar" in rebuts["proposant@example.com"].subject
    # Re-run: nobody is told twice.
    assert _send_top() == {}


@pytest.mark.django_db
def test_entering_only_a_territorial_top_is_news_too(artista):
    a, c = artista
    _gestor(_user("gestor"), a)
    TopSetmanal.objects.create(
        territori="VAL", setmana=SETMANA, posicio=1, score_setmanal=1, canco=c
    )
    html = _send_top()["gestor@example.com"].alternatives[0][0]
    assert "top del País Valencià" in html and "número 1" in html


@pytest.mark.django_db
def test_opted_out_users_get_none_of_these_mails(artista):
    a, c = artista
    u = _user("gestor")
    _gestor(u, a)
    PerfilUsuari.objects.filter(usuari=u).update(vol_avis_top=False)
    TopSetmanal.objects.create(
        territori="PPCC", setmana=SETMANA, posicio=1, score_setmanal=1, canco=c
    )
    HistorialRevisio.objects.create(
        canco_nom="X", artista_nom=a.nom, decisio="aprovada", motiu="ok"
    )
    assert _send_top() == {}
    call_command("avisar_gestors_activitat", send=True)
    assert mail.outbox == []


@pytest.mark.django_db
def test_decisions_are_told_once_and_only_when_there_are_new_ones(artista):
    a, _ = artista
    _gestor(_user("gestor"), a)
    HistorialRevisio.objects.create(
        canco_nom="Bona", artista_nom=a.nom, decisio="aprovada", motiu="ok"
    )
    HistorialRevisio.objects.create(
        canco_nom="Aliena",
        artista_nom=a.nom,
        decisio="rebutjada",
        motiu="desvincular_canco",
    )
    mail.outbox.clear()
    call_command("avisar_gestors_activitat", send=True)
    assert len(mail.outbox) == 1
    html = mail.outbox[0].alternatives[0][0]
    assert "Bona" in html and "Aliena" in html
    call_command("avisar_gestors_activitat", send=True)
    assert len(mail.outbox) == 1


@pytest.mark.django_db
def test_a_pending_collaboration_invite_is_announced(artista):
    a, _ = artista
    _gestor(_user("gestor"), a)
    InvitacioColaboracioIG.objects.create(
        artista=a,
        username_snapshot="pujaamunt",
        ig_media_id="1",
        tipus_publicacio="nous_singles",
        data_invitacio=timezone.now(),
    )
    mail.outbox.clear()
    call_command("avisar_gestors_activitat", send=True)
    assert [m.subject for m in mail.outbox] == [
        "TopQuaranta · Puja Amunt ha sortit al nostre Instagram"
    ]


@pytest.mark.django_db
def test_incomplete_profile_is_nudged_exactly_once(artista):
    a, _ = artista
    Artista.objects.filter(pk=a.pk).update(instagram_url="", bio="")
    _gestor(_user("gestor"), a)
    mail.outbox.clear()
    call_command("avisar_gestors_activitat", send=True)
    call_command("avisar_gestors_activitat", send=True)
    assert len(mail.outbox) == 1
    assert "Instagram" in mail.outbox[0].alternatives[0][0]


@pytest.mark.django_db
def test_year_summary_only_for_artists_that_charted(artista):
    a, c = artista
    _gestor(_user("gestor"), a)
    mail.outbox.clear()
    call_command("enviar_resum_any", **{"any": 2026, "send": True})
    assert mail.outbox == []
    TopSetmanal.objects.create(
        territori="CAT", setmana=SETMANA, posicio=3, score_setmanal=1, canco=c
    )
    call_command("enviar_resum_any", **{"any": 2026, "send": True})
    call_command("enviar_resum_any", **{"any": 2026, "send": True})
    assert len(mail.outbox) == 1
    assert "Cançó Nova" in mail.outbox[0].alternatives[0][0]


@pytest.mark.django_db
def test_a_homonym_s_decisions_never_reach_this_manager(artista):
    a, _ = artista
    _gestor(_user("gestor"), a)
    HistorialRevisio.objects.create(
        canco_nom="D'un altre",
        artista_nom=a.nom,
        artista_deezer_id=999,
        decisio="rebutjada",
        motiu="desvincular_canco",
    )
    mail.outbox.clear()
    call_command("avisar_gestors_activitat", send=True)
    assert mail.outbox == []
