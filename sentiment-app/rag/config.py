"""Paramètres du RAG et chemins relatifs au projet."""
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class RagConfig:
    corpus: Path = ROOT / "data/corpus"
    chroma: Path = ROOT / "data/chroma"
    embedding: str = "ibm-granite/granite-embedding-107m-multilingual"
    seuil: float = 0.63
    nettoyer: bool = True

    def __post_init__(self) -> None:
        if not 0 <= self.seuil <= 1:
            raise ValueError("RAG_SEUIL doit être compris entre 0 et 1.")

    @classmethod
    def from_env(cls) -> "RagConfig":
        load_dotenv(ROOT / ".env")
        return cls(
            corpus=ROOT / os.getenv("RAG_CORPUS_DIR", "data/corpus"),
            chroma=ROOT / os.getenv("CHROMA_DIR", "data/chroma"),
            embedding=os.getenv("EMB_MODEL", cls.embedding),
            seuil=float(os.getenv("RAG_SEUIL", cls.seuil)),
            nettoyer=os.getenv("RAG_NETTOYER", "1") != "0",
        )
