"""Commande « sentiment » : sentiment "texte" [--json]."""

import argparse
import json
import sys

from sentiment_app import __version__, predict


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="sentiment",
        description="Classe le sentiment d'un avis en français.",
    )
    parser.add_argument("texte", nargs="+", help="l'avis à classer")
    parser.add_argument("--json", action="store_true", help="sortie JSON")
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    args = parser.parse_args(argv)

    try:
        resultat = predict(" ".join(args.texte))
    except ValueError as exc:
        print(f"erreur : {exc}", file=sys.stderr)
        return 2

    if args.json:
        sortie = {**resultat, "label": resultat["label"].lower()}
        print(json.dumps(sortie, ensure_ascii=False))
    else:
        print(f"{resultat['label'].lower()} (confiance {resultat['score']:.0%})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
