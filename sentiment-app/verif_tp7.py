"""Vérifie le poste et les modèles nécessaires au TP7."""
import json
import shutil
import sys
from importlib.metadata import version
from time import perf_counter

from llm.client import LLMClient, LLMConfig
from rag.config import ROOT, RagConfig
from rag.embeddings import Embeddings


def dependances():
    noms = ("torch", "sentence-transformers", "chromadb", "httpx", "pydantic", "python-dotenv")
    return ", ".join(f"{nom} {version(nom)}" for nom in noms)


def generation(client: LLMClient):
    debut = perf_counter()
    resultat = client.chat([
        {"role": "system", "content": "Réponds sous forme de JSON."},
        {"role": "user", "content": 'Renvoie un objet JSON contenant la clé "ok".'},
    ], json_mode=True)
    if not isinstance(json.loads(resultat.content), dict):
        raise ValueError("La génération n'a pas renvoyé d'objet JSON.")
    return f"Objet JSON reçu en {perf_counter() - debut:.2f} s"


def embeddings(config: RagConfig):
    model = Embeddings(config.embedding)
    a, b, c = model.encode(["livraison du colis", "réception du paquet", "une recette de tarte"])
    proche = sum(x * y for x, y in zip(a, b, strict=True))
    loin = sum(x * y for x, y in zip(a, c, strict=True))
    return f"dimension {len(a)}, scores proche {proche:.3f} / éloigné {loin:.3f}"


def modele_present(client: LLMClient) -> str:
    if client.config.model not in client.models():
        raise ValueError(f"Modèle absent : ollama pull {client.config.model}")
    return client.config.model


def espace_disque() -> str:
    libres = shutil.disk_usage(ROOT).free / 1024**3
    if libres < 2:
        raise ValueError(f"{libres:.1f} Gio libres, prévoyez au moins 2 Gio pour les données locales.")
    return f"{libres:.1f} Gio libres"


def main() -> int:
    config = RagConfig.from_env()
    client = LLMClient(LLMConfig.from_env())
    verifications = [
        ("P1 Python", lambda: sys.version.split()[0]),
        ("P2 Dépendances", dependances),
        ("P3 Ollama", lambda: f"{len(client.models())} modèles disponibles"),
        ("P4 Modèle choisi", lambda: modele_present(client)),
        ("P5 Génération", lambda: generation(client)),
        ("P6 Embeddings hors ligne", lambda: embeddings(config)),
        ("P7 Disque", espace_disque),
    ]
    reussis = 0
    for nom, verifier in verifications:
        try:
            print(f"{nom} — OK — {verifier()}")
        except Exception as exc:
            print(f"{nom} — ÉCHEC — {exc}")
        else:
            reussis += 1
    print(f"{reussis}/{len(verifications)} vérifications réussies")
    return int(reussis != len(verifications))


if __name__ == "__main__":
    raise SystemExit(main())
