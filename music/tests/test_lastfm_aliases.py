"""ArtistaLastfmAlias model + signal-summing behaviour.

Designed 2026-05-01 after the Delên-style fragmentation case: an
artist scrobbled with multiple spellings ('Boira' / 'Böira') ends
up on multiple Last.fm pages with separate playcounts. Confirmed
aliases sum into the canonical signal.
"""

from __future__ import annotations

import pytest

from music.models import Artista, ArtistaLastfmAlias


@pytest.fixture
def artista(db):
    return Artista.objects.create(nom="Boira", lastfm_nom="Boira", aprovat=True)


@pytest.mark.django_db
def test_alias_default_state_is_pending(artista):
    """A freshly-detected candidate is neither confirmed nor rejected."""
    a = ArtistaLastfmAlias.objects.create(artista=artista, nom="Böira")
    assert a.confirmat is False
    assert a.rebutjat is False
    assert a.confirmat_at is None
    # __str__ flags the state for staff debugging.
    assert "pendent" in str(a)


@pytest.mark.django_db
def test_alias_unique_per_artist_name_pair(artista):
    """Re-running the detector mustn't insert duplicates."""
    ArtistaLastfmAlias.objects.create(artista=artista, nom="Böira")
    from django.db import IntegrityError

    with pytest.raises(IntegrityError):
        ArtistaLastfmAlias.objects.create(artista=artista, nom="Böira")
