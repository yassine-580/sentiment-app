"""Interface publique de prédiction du paquet."""

from functools import lru_cache
from importlib.resources import files
from typing import Literal, TypedDict

import joblib

SEUIL_ABSTENTION = 0.60
ETIQUETTES: dict[str, Literal["POSITIVE", "NEGATIVE", "INDETERMINE"]] = {
    "POSITIVE": "POSITIVE",
    "NEGATIVE": "NEGATIVE",
    "INDETERMINE": "INDETERMINE",
}


class Resultat(TypedDict):
    label: Literal["POSITIVE", "NEGATIVE", "INDETERMINE"]
    score: float


@lru_cache(maxsize=1)
def charger_modele():
    """Charge le modèle embarqué dans le paquet installé."""
    modele = files("sentiment_app").joinpath("modele", "sentiment.joblib")
    with modele.open("rb") as fichier:
        return joblib.load(fichier)


def predict(texte: str) -> Resultat:
    """Classe un avis français et renvoie son étiquette et son score."""
    if not isinstance(texte, str) or not texte.strip():
        raise ValueError("texte vide")

    modele = charger_modele()
    probabilites = modele.predict_proba([texte])[0]
    index = int(probabilites.argmax())
    etiquette_modele = str(modele.classes_[index])
    try:
        label = ETIQUETTES[etiquette_modele]
    except KeyError as exc:
        raise RuntimeError(f"Étiquette de modèle inconnue : {etiquette_modele}") from exc

    score = round(float(probabilites[index]), 4)
    if label in {"POSITIVE", "NEGATIVE"} and score < SEUIL_ABSTENTION:
        label = "INDETERMINE"
    return {"label": label, "score": score}
