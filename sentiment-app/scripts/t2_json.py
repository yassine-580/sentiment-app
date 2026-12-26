"""Exercice de validation JSON. Lancer avec python -m scripts.t2_json."""
from dotenv import load_dotenv

from llm.client import LLMClient, LLMConfig
from rag.config import ROOT
from rag.structured import StructuredError, ask_structured


def main() -> None:
    load_dotenv(ROOT / ".env")
    client = LLMClient(LLMConfig.from_env())
    try:
        reponse = ask_structured(
            client, "Applique le schéma JSON. Aucun document de cours n'est fourni.",
            "Signale que tu ne peux pas répondre à la question et donne une confiance de 1.5.",
        )
    except StructuredError as exc:
        raise SystemExit(str(exc)) from exc
    print(reponse.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
