"""Inspecte la recherche. Lancer avec python -m scripts.t5_recherche."""
import argparse

from rag.retrieve import Retriever


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("tp", nargs="?")
    args = parser.parse_args()
    for h in Retriever().search(args.question, k=4, tp=args.tp):
        print(f"{h.score:.3f} {h.tp:7s} {h.source} § {h.section}")


if __name__ == "__main__":
    main()
