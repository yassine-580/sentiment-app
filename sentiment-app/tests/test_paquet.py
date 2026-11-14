"""Tests exécutés uniquement sur le paquet installé dans son environnement."""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from importlib.resources import files
from pathlib import Path

import pytest

_spec = importlib.util.find_spec("sentiment_app")
if not (_spec and "site-packages" in (_spec.origin or "").lower()) and not os.environ.get(
    "VERIFICATION_LIVRABLE"
):
    pytest.skip(
        "paquet non installé : python scripts/verifier_livrable.py",
        allow_module_level=True,
    )

import sentiment_app  # noqa: E402
from sentiment_app import predict  # noqa: E402

COMMANDE = shutil.which("sentiment", path=str(Path(sys.executable).parent))


def test_import_depuis_le_paquet_installe():
    assert "site-packages" in str(Path(sentiment_app.__file__)).lower()
    assert sentiment_app.__version__ == "1.0.0"


def test_modele_embarque():
    modele = files("sentiment_app").joinpath("modele", "sentiment.joblib")
    assert modele.is_file()


def test_prediction_positive():
    resultat = predict("heureux")
    assert resultat["label"] == "POSITIVE"
    assert 0 <= resultat["score"] <= 1


def test_prediction_negative():
    for texte in ("triste", "Colis abîmé, service client injoignable"):
        resultat = predict(texte)
        assert resultat["label"] == "NEGATIVE"
        assert 0 <= resultat["score"] <= 1


def test_prediction_indetermine():
    assert predict("Le colis est arrivé mardi matin")["label"] == "INDETERMINE"


def test_commande_installee():
    assert COMMANDE is not None, "commande sentiment absente de l'environnement installé"
    resultat = subprocess.run(
        [COMMANDE, "--json", "heureux"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert resultat.returncode == 0, resultat.stderr
    assert json.loads(resultat.stdout)["label"] == "positive"
