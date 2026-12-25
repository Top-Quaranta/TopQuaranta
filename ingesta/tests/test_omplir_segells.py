"""The label comes from Deezer's album detail; a failed call is not an answer."""

from unittest import mock

import pytest
from django.core.management import call_command

from music.models import Album, Artista


@pytest.mark.django_db
def test_fills_labels_marks_the_ones_without_and_retries_failures():
    a = Artista.objects.create(nom="A", slug="a", aprovat=True)
    amb = Album.objects.create(nom="Amb", slug="amb", artista=a, deezer_id=1)
    sense = Album.objects.create(nom="Sense", slug="sense", artista=a, deezer_id=2)
    falla = Album.objects.create(nom="Falla", slug="falla", artista=a, deezer_id=3)
    respostes = {1: "Halley Records", 2: "", 3: None}
    with mock.patch(
        "ingesta.clients.deezer.get_album_label", side_effect=respostes.get
    ) as crida:
        call_command("omplir_segells")
        call_command("omplir_segells")
    for x in (amb, sense, falla):
        x.refresh_from_db()
    assert amb.label == "Halley Records"
    assert sense.label == "?"  # asked and answered: never asked again
    assert falla.label == ""  # the call failed: asked again next night
    assert sorted(c.args[0] for c in crida.call_args_list) == [1, 2, 3, 3]
