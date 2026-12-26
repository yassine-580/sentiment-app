"""Encodage des passages par Granite, sur CPU et depuis le cache local."""
import os
from threading import Lock


class Embeddings:
    def __init__(self, name: str):
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
        from sentence_transformers import SentenceTransformer

        self.name = name
        self.model = SentenceTransformer(
            name, device="cpu", local_files_only=True, trust_remote_code=False,
        )
        self._lock = Lock()

    def encode(self, texts: list[str]) -> list[list[float]]:
        with self._lock:
            return self.model.encode(
                texts, normalize_embeddings=True, show_progress_bar=False,
            ).tolist()

    def compter_tronques(self, texts: list[str]) -> int:
        tokens = self.model.tokenizer(texts, truncation=False, return_length=True)
        return sum(taille > self.model.max_seq_length for taille in tokens["length"])
