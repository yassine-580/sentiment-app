"""Indexe les fichiers Markdown du cours et retire les passages obsolètes."""
import argparse
from pathlib import Path

from rag.chunking import Chunk, decouper
from rag.config import RagConfig
from rag.embeddings import Embeddings
from rag.index import ChromaIndex, lots


def preparer_corpus(racine: Path, *, nettoyer: bool) -> dict[str, list[Chunk]]:
    if not racine.is_dir():
        raise ValueError(f"Dossier du corpus introuvable : {racine}")
    documents = {}
    for chemin in sorted(racine.rglob("*.md")):
        if chemin.is_symlink() or not chemin.is_file() or not chemin.resolve().is_relative_to(racine.resolve()):
            continue
        source = chemin.relative_to(racine).as_posix()
        documents[source] = decouper(chemin.read_text(encoding="utf-8-sig"), source, nettoyer=nettoyer)
    return documents


def ingest(config: RagConfig, *, vider: bool = False) -> int:
    documents = preparer_corpus(config.corpus, nettoyer=config.nettoyer)
    chunks = [chunk for passages in documents.values() for chunk in passages]
    if not chunks:
        raise ValueError("Aucun passage à indexer. Vérifiez les fichiers Markdown du corpus.")
    embeddings = Embeddings(config.embedding)
    vectors = []
    for source, passages in documents.items():
        tronques = 0
        for batch in lots(passages):
            textes = [f"{chunk.section}\n{chunk.texte}" for chunk in batch]
            vectors.extend(embeddings.encode(textes))
            tronques += embeddings.compter_tronques(textes)
        print(f"{source} : {len(passages)} passages, {tronques} tronqués à l'encodage.")

    index = ChromaIndex(config.chroma, config.embedding, vider=vider)
    index.sync(chunks, vectors)
    return index.count()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vider", action="store_true", help="Reconstruire la collection Chroma.")
    args = parser.parse_args()
    try:
        total = ingest(RagConfig.from_env(), vider=args.vider)
    except (ValueError, OSError, ImportError) as exc:
        parser.exit(1, f"{exc}\n")
    print(f"Total : {total} passages indexés.")


if __name__ == "__main__":
    main()
