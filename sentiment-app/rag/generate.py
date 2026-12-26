"""Recherche, réponse structurée et contrôle des références."""
from time import perf_counter

from llm.client import LLMClient, LLMConfig
from rag.config import RagConfig
from rag.prompts import SYSTEME, donnees_question
from rag.retrieve import Retriever
from rag.schemas import Citation, Passage, RagAnswer, RagResult, RagStats
from rag.structured import StructuredError, ask_structured

ABSTENTION = "Les passages du cours ne suffisent pas pour répondre à cette question."


def verifier_citations(citations: list[Citation], passages: list[Passage]) -> list[Citation]:
    valides = []
    for citation in citations:
        extrait = " ".join(citation.extrait.split())
        if any(
            citation.source == p.source
            and citation.section == p.section
            and extrait in " ".join(p.texte.split())
            for p in passages
        ):
            valides.append(citation)
    return valides


class RagPipeline:
    def __init__(
        self, config: RagConfig | None = None, *,
        retriever: Retriever | None = None, client: LLMClient | None = None,
    ):
        self.config = config or RagConfig.from_env()
        self.client = client or LLMClient(LLMConfig.from_env())
        self.retriever = retriever or Retriever(self.config)

    def stats(self) -> RagStats:
        return RagStats(
            chunks=self.retriever.count(), modele_llm=self.client.config.model,
            modele_embedding=self.config.embedding, seuil=self.config.seuil,
        )

    def ask(self, question: str, *, k: int = 4, tp: str | None = None) -> RagResult:
        debut = perf_counter()
        passages = self.retriever.search(question, k=k, tp=tp)
        retenus = [p for p in passages if p.score >= self.config.seuil]
        reponse = RagAnswer(reponse=ABSTENTION, citations=[], confiance=0, hors_corpus=True)
        rejetees = 0

        if retenus:
            try:
                proposition = ask_structured(
                    self.client, SYSTEME, donnees_question(question, retenus),
                )
            except StructuredError:
                proposition = None
            if proposition is not None and not proposition.hors_corpus:
                citations = verifier_citations(proposition.citations, retenus)
                rejetees = len(proposition.citations) - len(citations)
                if citations:
                    proposition.citations = citations
                    reponse = proposition

        return RagResult(
            **reponse.model_dump(), passages=passages,
            llm_appele=bool(retenus), citations_rejetees=rejetees,
            latence_ms=round((perf_counter() - debut) * 1000),
        )
