"""Affiche les similarités cosinus. Lancer avec python -m scripts.t3_similarites."""
from math import sqrt

from rag.config import RagConfig
from rag.embeddings import Embeddings

PHRASES = [
    "Lancer le serveur de suivi MLflow.",
    "Démarrer l'interface qui répertorie les expériences.",
    "Construire une image Docker.",
    "Exécuter docker compose up --build.",
    "Préparer une tarte aux pommes.",
]


def main() -> None:
    vecteurs = Embeddings(RagConfig.from_env().embedding).encode(PHRASES)
    norme = sqrt(sum(x * x for x in vecteurs[0]))
    print(f"Dimension : {len(vecteurs[0])}, norme du premier vecteur : {norme:.2f}")
    for phrase, vecteur in zip(PHRASES, vecteurs, strict=True):
        ligne = [sum(a * b for a, b in zip(vecteur, autre, strict=True)) for autre in vecteurs]
        print(" ".join(f"{score:.2f}" for score in ligne), phrase)


if __name__ == "__main__":
    main()
