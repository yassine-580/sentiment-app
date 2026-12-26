"""Évalue la recherche seule ou le RAG complet sur les questions annotées."""
import argparse
import json
from pathlib import Path

from pydantic import BaseModel

from llm.client import LLMError
from rag.config import ROOT, RagConfig
from rag.generate import RagPipeline
from rag.retrieve import Retriever
from rag.schemas import RagRequest


class Cas(RagRequest):
    sources: dict[str, list[str]]
    mots_cles: list[str]
    hors_corpus: bool


def correspond(cas: Cas, source: str, section: str) -> bool:
    sections = cas.sources.get(source)
    return sections is not None and (not sections or section in sections)


def ratio(n: int, total: int) -> float | None:
    return round(n / total, 4) if total else None


def evaluer(cas_tests: list[Cas], retriever: Retriever, pipeline: RagPipeline | None) -> dict:
    scores_in, scores_out, details = [], [], []
    trouves = citations = fideles = abstentions = appels = rejetees = 0
    for cas in cas_tests:
        reponse = pipeline.ask(cas.question, k=cas.k, tp=cas.tp) if pipeline else None
        passages = reponse.passages if reponse else retriever.search(cas.question, k=cas.k, tp=cas.tp)
        score = passages[0].score if passages else None
        attendu = any(correspond(cas, p.source, p.section) for p in passages)
        detail = {
            "question": cas.question, "attendu_hors": cas.hors_corpus,
            "passage_attendu_trouve": attendu, "score_top": score,
        }
        if cas.hors_corpus:
            scores_out.append(score)
        else:
            scores_in.append(score)
            trouves += attendu
        if reponse is not None:
            appels += reponse.llm_appele
            rejetees += reponse.citations_rejetees
            detail.update(
                obtenu_hors=reponse.hors_corpus,
                citations_rejetees=reponse.citations_rejetees,
                reponse=reponse.reponse,
                sources_citees=[c.source + " § " + c.section for c in reponse.citations],
            )
            if cas.hors_corpus:
                abstentions += reponse.hors_corpus
            elif not reponse.hors_corpus:
                citations += any(correspond(cas, c.source, c.section) for c in reponse.citations)
                fideles += bool(cas.mots_cles) and all(
                    mot.casefold() in reponse.reponse.casefold() for mot in cas.mots_cles
                )
        details.append(detail)

    comparaison_in = [s for s in scores_in if s is not None]
    comparaison_out = [s for s in scores_out if s is not None]
    metrics = {
        "rappel@k": ratio(trouves, len(scores_in)),
        "score_top_min_in": min(comparaison_in, default=None),
        "score_top_max_out": max(comparaison_out, default=None),
    }
    if pipeline:
        metrics.update(
            exactitude_citations=ratio(citations, len(scores_in)),
            fidelite_mots_cles=ratio(fideles, len(scores_in)),
            abstention_hors_corpus=ratio(abstentions, len(scores_out)),
            appels_llm=appels,
            citations_rejetees=rejetees,
        )
    return {"metriques": metrics, "details": details}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recherche", action="store_true", help="Évaluer sans appeler Ollama.")
    parser.add_argument("--questions", type=Path, default=ROOT / "data/eval/questions.jsonl")
    args = parser.parse_args()
    try:
        cas = [
            Cas.model_validate_json(line) for line in args.questions.read_text(encoding="utf-8-sig").splitlines()
            if line.strip()
        ]
        if not cas:
            raise ValueError("Le fichier de questions est vide.")
        config = RagConfig.from_env()
        retriever = Retriever(config)
        if retriever.count() == 0:
            raise ValueError("L'index est vide. Lancez python -m rag.ingest.")
        pipeline = None if args.recherche else RagPipeline(config, retriever=retriever)
        resultats = evaluer(cas, retriever, pipeline)
    except (OSError, ValueError, ImportError, LLMError) as exc:
        parser.exit(1, f"{exc}\n")
    print(json.dumps(resultats, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
