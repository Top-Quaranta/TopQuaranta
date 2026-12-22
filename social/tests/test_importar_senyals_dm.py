"""An inbox name is only trusted when it points at exactly one artist."""

from __future__ import annotations

import json

import pytest
from django.core.management import call_command

from music.models import Artista
from social.models import SenyalDM


@pytest.mark.django_db
def test_nomes_es_desa_el_que_casa_amb_un_sol_artista_aprovat(tmp_path):
    bo = Artista.objects.create(nom="Durum Hawai", slug="durum-hawai", aprovat=True)
    Artista.objects.create(nom="Cor", slug="cor", aprovat=True)
    Artista.objects.create(nom="COR", slug="cor-2", aprovat=True)
    Artista.objects.create(nom="Descartat", slug="descartat", aprovat=False)
    f = tmp_path / "s.json"
    f.write_text(
        json.dumps(
            [
                ["DURUM HAWAI", 15, 5, 3, "2026-10-30"],
                ["Cor", 2, 0, 6, "2026-10-15"],
                ["Descartat", 1, 0, 0, "2026-10-01"],
                ["Ningú conegut", 1, 0, 0, "2026-10-01"],
            ]
        )
    )

    call_command("importar_senyals_dm", str(f))
    call_command("importar_senyals_dm", str(f))  # idempotent

    s = SenyalDM.objects.get()
    assert s.artista == bo
    assert (s.missatges, s.mencions, s.reaccions) == (15, 5, 3)


@pytest.mark.django_db
def test_les_passades_sumen_i_repetir_no_dobla(tmp_path):
    """A pass over the inbox brings a few days at a time. Each day adds
    to what was there, an overlapping pass changes nothing, and a handle
    finds the artist even when the display name would not."""
    a = Artista.objects.create(
        nom="Trapella",
        slug="trapella",
        aprovat=True,
        instagram_url="https://www.instagram.com/djtrapella/",
    )
    primera = tmp_path / "a.json"
    primera.write_text(json.dumps([["@djtrapella", 1, 2, 0, "2026-12-01"]]))
    segona = tmp_path / "b.json"
    segona.write_text(
        json.dumps(
            [
                ["@djtrapella", 1, 2, 0, "2026-12-01"],
                ["@djtrapella", 0, 1, 1, "2026-12-10"],
            ]
        )
    )

    call_command("importar_senyals_dm", str(primera))
    call_command("importar_senyals_dm", str(segona))
    call_command("importar_senyals_dm", str(segona))

    files = SenyalDM.objects.filter(artista=a)
    assert files.count() == 2
    assert sum(f.mencions for f in files) == 3
    assert sum(f.missatges for f in files) == 1


@pytest.mark.django_db
def test_una_exportacio_completa_substitueix_el_que_hi_havia(tmp_path):
    a = Artista.objects.create(nom="Sequoia", slug="sequoia", aprovat=True)
    SenyalDM.objects.create(artista=a, data="2026-12-01", mencions=2)
    f = tmp_path / "e.json"
    f.write_text(json.dumps([["Sequoia", 4, 5, 6, "2026-12-20"]]))

    call_command("importar_senyals_dm", str(f), "--substitueix")

    s = SenyalDM.objects.get()
    assert (s.missatges, s.mencions, s.reaccions) == (4, 5, 6)


@pytest.mark.django_db
def test_els_magrada_i_els_comentaris_entren_al_mateix_dia(tmp_path):
    """The notifications pass brings likes and comments; they land on
    the row of that day without touching what the inbox pass counted."""
    a = Artista.objects.create(nom="Sequoia", slug="sequoia", aprovat=True)
    SenyalDM.objects.create(artista=a, data="2026-12-21", mencions=2)
    f = tmp_path / "n.json"
    f.write_text(json.dumps([["Sequoia", 0, 0, 0, "2026-12-21", 3, 1]]))

    call_command("importar_senyals_dm", str(f))

    s = SenyalDM.objects.get()
    assert (s.mencions, s.likes, s.comentaris) == (2, 3, 1)
