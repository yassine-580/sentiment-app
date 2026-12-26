"""Routes d'interrogation du cours."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from llm.client import LLMError
from rag.generate import RagPipeline
from rag.schemas import RagRequest, RagResult, RagStats

router = APIRouter(prefix="/v1/rag", tags=["RAG local"])


def pipeline(request: Request) -> RagPipeline:
    rag = getattr(request.app.state, "rag", None)
    if rag is None:
        raise HTTPException(
            status_code=503, detail="RAG désactivé. Configurez le TP7 et activez RAG_ENABLED=1.",
        )
    return rag


Pipeline = Annotated[RagPipeline, Depends(pipeline)]


@router.get("/stats", response_model=RagStats)
def stats(rag: Pipeline):
    return rag.stats()


@router.post("/ask", response_model=RagResult)
def ask(requete: RagRequest, rag: Pipeline):
    try:
        return rag.ask(requete.question, k=requete.k, tp=requete.tp)
    except LLMError as exc:
        raise HTTPException(status_code=503, detail="Ollama local est indisponible.") from exc
