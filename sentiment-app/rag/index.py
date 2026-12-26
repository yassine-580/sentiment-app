"""Collection Chroma persistante, alimentée avec nos propres embeddings."""
from collections.abc import Iterator
from pathlib import Path
from typing import TypeVar

from rag.chunking import Chunk
from rag.schemas import Passage

COLLECTION = "cours"
LOT = 128
T = TypeVar("T")


def lots(items: list[T]) -> Iterator[list[T]]:
    for debut in range(0, len(items), LOT):
        yield items[debut:debut + LOT]


class ChromaIndex:
    def __init__(self, path: Path, embedding: str, *, vider: bool = False):
        import chromadb
        from chromadb.config import Settings

        self.client = chromadb.PersistentClient(
            path=str(path), settings=Settings(anonymized_telemetry=False),
        )
        if vider and COLLECTION in self.client.list_collections():
            self.client.delete_collection(COLLECTION)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION,
            embedding_function=None,
            metadata={"hnsw:space": "cosine", "emb_model": embedding},
        )
        metadata = self.collection.metadata or {}
        if metadata.get("emb_model") != embedding or metadata.get("hnsw:space") != "cosine":
            raise ValueError("Index incompatible. Reconstruisez-le avec python -m rag.ingest --vider.")

    def count(self) -> int:
        return self.collection.count()

    def sync(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        if len(chunks) != len(vectors):
            raise ValueError("Chaque passage doit avoir un vecteur.")
        old = set(self.collection.get(include=[])["ids"])
        for batch in lots(list(zip(chunks, vectors, strict=True))):
            self.collection.upsert(
                ids=[chunk.id for chunk, _ in batch],
                documents=[chunk.texte for chunk, _ in batch],
                embeddings=[vector for _, vector in batch],
                metadatas=[
                    {"source": chunk.source, "section": chunk.section, "tp": chunk.tp}
                    for chunk, _ in batch
                ],
            )
        obsolete = sorted(old.difference(chunk.id for chunk in chunks))
        for batch in lots(obsolete):
            self.collection.delete(ids=batch)

    def search(self, vector: list[float], *, k: int, tp: str | None) -> list[Passage]:
        total = self.count()
        if total == 0:
            return []
        resultats = self.collection.query(
            query_embeddings=[vector],
            n_results=min(k, total),
            where={"tp": tp} if tp else None,
            include=["documents", "metadatas", "distances"],
        )
        return [
            Passage(
                source=metadata["source"], section=metadata["section"], tp=metadata["tp"],
                texte=texte, score=1 - distance,
            )
            for texte, metadata, distance in zip(
                resultats["documents"][0], resultats["metadatas"][0],
                resultats["distances"][0], strict=True,
            )
        ]
