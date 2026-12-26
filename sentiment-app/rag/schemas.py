"""Schémas du modèle et des échanges HTTP."""
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

NonVide = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Question = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)]
NomTP = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"(?i)^(?:TP[0-9]+|AUTRE)$")]


class Citation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source: NonVide
    section: NonVide
    extrait: NonVide


class RagAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reponse: NonVide
    citations: list[Citation] = Field(max_length=10)
    confiance: float = Field(ge=0, le=1)
    hors_corpus: bool

    @model_validator(mode="after")
    def verifier_abstention(self) -> Self:
        if self.hors_corpus == bool(self.citations):
            raise ValueError("Une réponse doit être citée. Une abstention est sans citation.")
        return self


class RagRequest(BaseModel):
    question: Question
    tp: NomTP | None = None
    k: int = Field(default=4, ge=1, le=8)


class Passage(BaseModel):
    source: str
    section: str
    tp: str
    texte: str
    score: float


class RagResult(RagAnswer):
    passages: list[Passage]
    llm_appele: bool
    citations_rejetees: int
    latence_ms: int


class RagStats(BaseModel):
    chunks: int
    modele_llm: str
    modele_embedding: str
    seuil: float
    local: bool = True
