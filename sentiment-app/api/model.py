"""Règles métier et seuil d'abstention de l'API."""
from typing import Literal, TypedDict

from src import predict as prediction

SEUIL_ABSTENTION = 0.60
Label = Literal["POSITIVE", "NEGATIVE", "INDETERMINE"]


class Verdict(TypedDict):
    label: Label
    score: float
    text: str


def load_model():
    return prediction.charger_modele()


def classifier(text: str) -> Verdict:
    resultat = prediction.predict(text)
    label: Label = "INDETERMINE" if resultat["score"] < SEUIL_ABSTENTION else resultat["label"]
    return {"label": label, "score": resultat["score"], "text": resultat["text"]}
