"""Premier échange avec Ollama. Lancer avec python -m scripts.t1_appel."""
from time import perf_counter

from dotenv import load_dotenv

from llm.client import LLMClient, LLMConfig
from rag.config import ROOT


def main() -> None:
    load_dotenv(ROOT / ".env")
    client = LLMClient(LLMConfig.from_env())
    print(f"Modèle : {client.config.model}, local : True")
    for question in ["À quoi sert une image Docker ?", "Pourquoi séparer entraînement et test ?"]:
        debut = perf_counter()
        reponse = client.chat([
            {"role": "system", "content": "Réponds en une phrase, en français."},
            {"role": "user", "content": question},
        ])
        print(question, reponse.content, sep="\n")
        print(f"{perf_counter() - debut:.2f} s, {reponse.prompt_tokens} tokens en entrée, "
              f"{reponse.completion_tokens} tokens en sortie.\n")


if __name__ == "__main__":
    main()
