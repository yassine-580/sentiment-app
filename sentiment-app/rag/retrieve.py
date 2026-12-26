"""Recherche cosinus sur les passages indexés."""
from rag.config import RagConfig
from rag.embeddings import Embeddings
from rag.index import ChromaIndex
from rag.schemas import Passage


class Retriever:
    def __init__(self, config: RagConfig | None = None):
        config = config or RagConfig.from_env()
        self.index = ChromaIndex(config.chroma, config.embedding)
        self.embeddings = Embeddings(config.embedding)

    def count(self) -> int:
        return self.index.count()

    def search(self, question: str, *, k: int = 4, tp: str | None = None) -> list[Passage]:
        if self.count() == 0:
            return []
        vector, = self.embeddings.encode([question])
        return self.index.search(vector, k=k, tp=tp.upper() if tp else None)
