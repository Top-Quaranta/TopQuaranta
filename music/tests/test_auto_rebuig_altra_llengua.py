"""Automatic rejection needs BOTH voters, can be undone, and never trains
the model that cast one of the votes."""

from __future__ import annotations

import pytest
from rest_framework.test import APIClient

from music.constants import MOTIU_AUTO_ALTRA_LLENGUA
from music.ml import maybe_auto_decide
from music.models import Album, Artista, Canco, HistorialRevisio


@pytest.fixture
def artista(db):
    return Artista.objects.create(nom="Grup", slug="grup", aprovat=True)


def _canco(artista, n, **kw):
    album = Album.objects.create(nom=f"A{n}", slug=f"a{n}", artista=artista)
    base = dict(
        nom=f"C{n}",
        slug=f"c{n}",
        artista=artista,
        album=album,
        deezer_id=n,
        isrc=f"ES00000000{n:02d}",
        ml_classe="C",
        ml_confianca=0.1,
        whisper_lang="en",
        whisper_p=0.95,
    )
    return Canco.objects.create(**{**base, **kw})


@pytest.mark.django_db
def test_only_class_c_with_confident_other_language_is_rejected(artista):
    clara = _canco(artista, 1)
    casos = {
        "classe B": _canco(artista, 2, ml_classe="B", ml_confianca=0.5),
        "àudio català": _canco(artista, 3, whisper_lang="ca"),
        "anglès per sota de 0,90": _canco(artista, 4, whisper_p=0.89),
        "castellà per sota de 0,80": _canco(
            artista, 7, whisper_lang="es", whisper_p=0.79
        ),
        "rus per sota de 0,60": _canco(artista, 8, whisper_lang="ru", whisper_p=0.59),
        "sense àudio": _canco(artista, 5, whisper_lang="", whisper_p=None),
        "artista no aprovat": _canco(
            Artista.objects.create(nom="Altre", slug="altre", aprovat=False), 6
        ),
    }
    assert maybe_auto_decide(clara) == "rebutjada"
    clara.refresh_from_db()
    assert not clara.activa and not clara.verificada
    assert HistorialRevisio.objects.get(canco_isrc=clara.isrc).motiu == (
        MOTIU_AUTO_ALTRA_LLENGUA
    )
    # the bar is per language: Spanish from 0.80, a distant one from 0.60
    for n, lang, p in ((9, "es", 0.8), (10, "ru", 0.6)):
        assert maybe_auto_decide(_canco(artista, n, whisper_lang=lang, whisper_p=p))
    for nom, c in casos.items():
        assert maybe_auto_decide(c) is None, nom
        c.refresh_from_db()
        assert c.activa, nom


@pytest.mark.django_db
def test_staff_can_undo_it_and_the_song_ends_up_approved(artista, django_user_model):
    c = _canco(artista, 1)
    maybe_auto_decide(c)
    h = HistorialRevisio.objects.get(canco_isrc=c.isrc)
    staff = django_user_model.objects.create_user(
        username="s", email="s@example.com", password="x", is_staff=True
    )
    api = APIClient()
    assert api.get("/api/v1/staff/rebutjos-automatics/").status_code in (401, 403)
    api.force_authenticate(user=staff)
    llista = api.get("/api/v1/staff/rebutjos-automatics/").json()
    assert llista["total"] == 1 and llista["results"][0]["pk"] == h.pk
    assert api.post(f"/api/v1/staff/rebutjos-automatics/{h.pk}/desfer/").json() == {
        "ok": True,
        "aprovada": True,
    }
    c.refresh_from_db()
    h.refresh_from_db()
    assert c.verificada and c.activa and h.reconsiderada
    assert api.get("/api/v1/staff/rebutjos-automatics/").json()["results"] == []


@pytest.mark.django_db
def test_automatic_rejections_never_train_the_model(tmp_path, monkeypatch):
    from music import ml
    from music.constants import MIN_TRAINING_SAMPLES

    for i in range(MIN_TRAINING_SAMPLES + 5):
        HistorialRevisio.objects.create(
            canco_nom=f"auto {i}",
            artista_nom="Grup",
            decisio="rebutjada",
            motiu=MOTIU_AUTO_ALTRA_LLENGUA,
        )
    monkeypatch.setattr(ml, "MODEL_PATH", tmp_path / "model.joblib")
    monkeypatch.setattr(ml, "TFIDF_PATH", tmp_path / "tfidf.joblib")
    monkeypatch.setattr(ml, "_is_deploy_in_progress", lambda: False)
    assert ml.entrenar_model() is False
