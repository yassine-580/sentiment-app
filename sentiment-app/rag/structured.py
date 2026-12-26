"""Demande une réponse JSON et permet une seule tentative de correction."""
import json
from collections.abc import Callable

from pydantic import ValidationError

from llm.client import LLMClient
from rag.schemas import RagAnswer


class StructuredError(ValueError):
    """Sortie du modèle invalide après deux essais."""


def ask_structured(
    client: LLMClient, systeme: str, question: str,
    *, verifier: Callable[[RagAnswer], str | None] | None = None,
) -> RagAnswer:
    schema = json.dumps(RagAnswer.model_json_schema(), ensure_ascii=False)
    messages = [
        {"role": "system", "content": f"{systeme}\nRéponds avec un objet JSON de ce schéma : {schema}"},
        {"role": "user", "content": question},
    ]
    for _ in range(2):
        sortie = client.chat(messages, json_mode=True).content
        try:
            reponse = RagAnswer.model_validate_json(sortie)
        except ValidationError as exc:
            erreurs = exc.errors(include_input=False, include_url=False, include_context=False)
            correction = "Corrige la forme JSON. Erreurs : " + json.dumps(erreurs, ensure_ascii=False)
        else:
            correction = verifier(reponse) if verifier else None
            if correction is None:
                return reponse

        messages.extend([
            {"role": "assistant", "content": sortie[:4000]},
            {"role": "user", "content": correction},
        ])

    raise StructuredError("Réponse invalide après deux essais.")
