"""Demande un objet JSON et permet une seule correction de forme."""
import json

from pydantic import ValidationError

from llm.client import LLMClient
from rag.schemas import RagAnswer


class StructuredError(ValueError):
    """Sortie du modèle invalide après deux essais."""


def ask_structured(client: LLMClient, systeme: str, question: str) -> RagAnswer:
    schema = json.dumps(RagAnswer.model_json_schema(), ensure_ascii=False)
    messages = [
        {"role": "system", "content": f"{systeme}\nRéponds avec un objet JSON de ce schéma : {schema}"},
        {"role": "user", "content": question},
    ]
    for tentative in range(2):
        sortie = client.chat(messages, json_mode=True).content
        try:
            return RagAnswer.model_validate_json(sortie)
        except ValidationError as exc:
            if tentative == 1:
                raise StructuredError("Réponse JSON invalide après deux essais.") from exc
            erreurs = exc.errors(include_input=False, include_url=False, include_context=False)
            messages.extend([
                {"role": "assistant", "content": sortie[:4000]},
                {"role": "user", "content": "Corrige uniquement la forme JSON. Erreurs : "
                 + json.dumps(erreurs, ensure_ascii=False)},
            ])
    raise AssertionError("Nombre d'essais inattendu")
