"""The original date of a recording: oldest evidence wins, doubt changes nothing."""

from datetime import date

from ingesta.reedicions import data_original

AVUI = date(2026, 12, 27)


def test_a_new_song_has_no_older_date():
    # A single three weeks before the album, an ISRC from the year before.
    assert (
        data_original(
            date(2026, 3, 27),
            isrc="ES5062507201",
            deezer_per_isrc=date(2026, 3, 6),
            pista_youtube=date(2026, 3, 5),
            avui=AVUI,
        )
        is None
    )


def test_the_single_from_2023_inside_a_2026_album():
    assert data_original(
        date(2026, 3, 27),
        isrc="ES5062309501",
        deezer_per_isrc=date(2023, 7, 21),
        avui=AVUI,
    ) == (date(2023, 7, 21), "ISRC a Deezer")


def test_an_isrc_two_years_old_alone_proves_nothing_but_a_2001_one_does():
    assert data_original(date(2026, 4, 24), isrc="QZHN92492716", avui=AVUI) is None
    assert data_original(date(2026, 10, 22), isrc="ES8570114002", avui=AVUI) == (
        date(2001, 12, 31),
        "any de l'ISRC",
    )
    # 1999: two digits that would be the future are read as the last century.
    assert (
        data_original(date(2026, 1, 1), isrc="ES8579914002", avui=AVUI)[0].year == 1999
    )


def test_the_oldest_evidence_wins():
    assert data_original(
        date(2026, 11, 27),
        pista_youtube=date(2014, 11, 20),
        germana=date(2025, 1, 1),
        avui=AVUI,
    ) == (date(2014, 11, 20), "pista de YouTube")


import pytest  # noqa: E402


@pytest.mark.django_db
def test_the_report_lists_the_reissue_and_changes_nothing():
    from io import StringIO

    from django.core.management import call_command

    from music.models import Album, Artista, Canco

    a = Artista.objects.create(nom="Grup", slug="grup", aprovat=True)
    al = Album.objects.create(nom="Disc", slug="disc", artista=a)
    avui = date.today()
    vella = Canco.objects.create(
        nom="Vella",
        slug="vella",
        artista=a,
        album=al,
        deezer_id=1,
        verificada=True,
        data_llancament=avui,
        isrc="ES8570114002",
    )
    Canco.objects.create(
        nom="Nova",
        slug="nova",
        artista=a,
        album=al,
        deezer_id=2,
        verificada=True,
        data_llancament=avui,
    )
    out = StringIO()
    call_command("detectar_reedicions", "--sense-deezer", stdout=out)
    assert "Vella" in out.getvalue() and "Nova" not in out.getvalue()
    vella.refresh_from_db()
    assert vella.data_llancament == avui
    # With --aplicar the re-issue gets its original date; the new song stays.
    call_command("detectar_reedicions", "--sense-deezer", "--aplicar", stdout=out)
    vella.refresh_from_db()
    assert vella.data_llancament == date(2001, 12, 31)
    assert Canco.objects.get(nom="Nova").data_llancament == avui


def test_a_new_song_is_born_with_the_date_of_its_first_release(monkeypatch):
    from ingesta.clients import deezer
    from ingesta.reedicions import data_alta

    # The album is from April; Deezer knows the same ISRC as an October single.
    monkeypatch.setattr(
        deezer, "get_release_date_by_isrc", lambda i: date(2025, 10, 22)
    )
    assert data_alta(date(2026, 4, 16), "ES5062500001") == date(2025, 10, 22)
    # Deezer knows nothing older (or does not answer): the release date stands.
    monkeypatch.setattr(deezer, "get_release_date_by_isrc", lambda i: None)
    assert data_alta(date(2026, 4, 16), "ES5062500001") == date(2026, 4, 16)
