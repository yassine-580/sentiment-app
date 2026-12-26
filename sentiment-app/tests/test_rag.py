"""Tests du RAG sans serveur Ollama, avec une intégration Chroma facultative."""
import json
import socket

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from api import main
from llm.client import ChatResult, LLMClient, LLMConfig, LLMError
from rag.chunking import decouper
from rag.config import RagConfig
from rag.eval import Cas, evaluer
from rag.generate import RagPipeline
from rag.index import ChromaIndex
from rag.ingest import preparer_corpus
from rag.schemas import Passage, RagAnswer
from rag.structured import StructuredError, ask_structured

PASSAGE = Passage(
    source="TP6_docker.md", section="Modèle", tp="TP6",
    texte="Le chemin MODEL_PATH désigne le fichier monté en lecture seule.",
    score=0.91,
)
BONNE_CITATION = {"source": PASSAGE.source, "section": PASSAGE.section, "extrait": "monté en lecture seule"}


def sortie(citations=None, confiance=0.85, hors_corpus=False):
    return json.dumps({
        "reponse": "Le fichier est monté en lecture seule.",
        "citations": [BONNE_CITATION] if citations is None else citations,
        "confiance": confiance,
        "hors_corpus": hors_corpus,
    })


class FauxModele:
    config = LLMConfig()

    def __init__(self, *reponses):
        self.reponses = iter(reponses)
        self.appels = []

    def chat(self, messages, *, json_mode):
        self.appels.append((list(messages), json_mode))
        return ChatResult(next(self.reponses), 0, 0)


class FausseRecherche:
    def __init__(self, *passages):
        self.passages = passages

    def count(self):
        return len(self.passages)

    def search(self, question, *, k, tp):
        return [p for p in self.passages if tp is None or p.tp == tp.upper()][:k]


@pytest.fixture
def construire():
    def creer(*reponses, passages=(PASSAGE,)):
        modele = FauxModele(*reponses)
        pipeline = RagPipeline(RagConfig(), retriever=FausseRecherche(*passages), client=modele)
        return pipeline, modele

    return creer


def test_commentaires_html():
    texte = "## Titre\nAvant <!-- marqueur_classe --> après"
    assert "marqueur_classe" not in decouper(texte, "TP6.md")[0].texte
    assert "marqueur_classe" in decouper(texte, "TP6.md", nettoyer=False)[0].texte


def test_titre_dans_bloc_code():
    texte = "# Intro\n~~~python\n# Ce titre est du code\n~~~~\n# Étape\nContenu"
    chunks = decouper(texte, "fiche.md")
    assert [c.section for c in chunks] == ["Intro", "Étape"]
    assert "# Ce titre est du code" in chunks[0].texte
    assert chunks[0].tp == "AUTRE"


def test_fenetres_et_identifiants_stables():
    texte = "un deux trois quatre cinq six sept"
    chunks = decouper(texte, "TP12_fiche.md", mots_max=4, chevauchement=1)
    assert [c.texte for c in chunks] == ["un deux trois quatre", "quatre cinq six sept"]
    assert chunks == decouper(texte, "TP12_fiche.md", mots_max=4, chevauchement=1)
    assert {c.tp for c in chunks} == {"TP12"}
    assert len({c.id for c in chunks}) == 2


def test_ingestion_ignore_fichiers_hors_markdown(tmp_path):
    (tmp_path / "TP7_notes.md").write_text("# Cours\nTexte indexé", encoding="utf-8")
    (tmp_path / ".env").write_text("EXEMPLE=ne_pas_indexer", encoding="utf-8")
    assert list(preparer_corpus(tmp_path, nettoyer=True)) == ["TP7_notes.md"]


@pytest.mark.parametrize("confiance", [-0.1, 1.5])
def test_rejette_confiance_invalide(confiance):
    with pytest.raises(ValidationError):
        RagAnswer.model_validate_json(sortie(confiance=confiance))


@pytest.mark.parametrize("hors_corpus,citations", [(False, []), (True, [BONNE_CITATION])])
def test_coherence_de_la_reponse(hors_corpus, citations):
    with pytest.raises(ValidationError):
        RagAnswer.model_validate_json(sortie(citations=citations, hors_corpus=hors_corpus))


def test_second_essai_structure():
    client = FauxModele(sortie(confiance=1.5), sortie())
    assert ask_structured(client, "Consigne", "Question").confiance == 0.85
    assert [appel[1] for appel in client.appels] == [True, True]
    assert "confiance" in client.appels[-1][0][-1]["content"]


def test_maximum_deux_essais():
    client = FauxModele("invalide", "{}")
    with pytest.raises(StructuredError):
        ask_structured(client, "Consigne", "Question")
    assert len(client.appels) == 2


@pytest.mark.parametrize("passages", [(), (PASSAGE.model_copy(update={"score": 0.21}),)])
def test_abstention_sans_appel(construire, passages):
    pipeline, modele = construire(passages=passages)
    result = pipeline.ask("Que dit le cours ?")
    assert result.hors_corpus and not result.llm_appele and not modele.appels


def test_filtre_tp_sans_resultat(construire):
    pipeline, modele = construire()
    assert pipeline.ask("Que dit le TP ?", tp="TP7").hors_corpus
    assert not modele.appels


def test_passages_transmis_comme_donnees(construire):
    pipeline, modele = construire(sortie())
    result = pipeline.ask("Quel montage utilise le projet ?")
    assert not result.hors_corpus and result.llm_appele and result.citations[0].source == PASSAGE.source
    messages, _ = modele.appels[0]
    assert messages[0]["role"] == "system"
    assert PASSAGE.texte not in messages[0]["content"]
    assert json.loads(messages[1]["content"])["passages"][0]["texte"] == PASSAGE.texte


def test_citations_fabriquees(construire):
    invalide = sortie(citations=[{**BONNE_CITATION, "extrait": "fichier absent"}])
    pipeline, modele = construire(invalide, invalide)
    result = pipeline.ask("Quel montage utilise le projet ?")
    assert result.hors_corpus and result.citations_rejetees == 2 and not result.citations
    assert len(modele.appels) == 2


def test_correction_citation(construire):
    invalide = sortie(citations=[{**BONNE_CITATION, "extrait": "fichier absent"}])
    pipeline, modele = construire(invalide, sortie())
    result = pipeline.ask("Quel montage utilise le projet ?")
    assert not result.hors_corpus and result.citations_rejetees == 1
    assert result.citations[0].extrait == BONNE_CITATION["extrait"]
    assert "fragment exact" in modele.appels[1][0][-1]["content"]


def test_reference_source_section_obligatoires(construire):
    pipeline, _ = construire(sortie(citations=[
        {**BONNE_CITATION, "section": "Autre"},
        {**BONNE_CITATION, "source": "autre.md"},
        BONNE_CITATION,
    ]))
    result = pipeline.ask("Quel montage utilise le projet ?")
    assert not result.hors_corpus and result.citations_rejetees == 2
    assert len(result.citations) == 1


def test_pipeline_s_abstient_si_json_invalide(construire):
    pipeline, _ = construire("?", "{}")
    result = pipeline.ask("Quel montage utilise le projet ?")
    assert result.hors_corpus and result.llm_appele


def test_evaluation_recherche():
    cas = [
        Cas(question="Quel montage ?", sources={PASSAGE.source: [PASSAGE.section]},
            mots_cles=["lecture"], hors_corpus=False),
        Cas(question="Une autre question ?", sources={}, mots_cles=[], hors_corpus=True, tp="TP7"),
    ]
    resultat = evaluer(cas, FausseRecherche(PASSAGE), None)
    assert resultat["metriques"] == {
        "rappel@k": 1.0, "score_top_min_in": 0.91, "score_top_max_out": None,
    }


@pytest.mark.parametrize("url", ["http://ollama.example/v1", "http://127.0.0.1:11434", "https://127.0.0.1/v1"])
def test_client_refuse_cibles_non_locales_ou_mal_configurees(url):
    with pytest.raises(ValueError):
        LLMConfig(base_url=url)


def test_pas_de_sortie_reseau(monkeypatch):
    def interdit(*args, **kwargs):
        pytest.fail("Connexion réseau inattendue pendant le test")

    def mock_http(request):
        assert request.url.host == "127.0.0.1"
        assert request.url.path == "/v1/chat/completions"
        assert json.loads(request.content)["response_format"] == {"type": "json_object"}
        return httpx.Response(200, json={"choices": [{"message": {"content": sortie()}}]})

    httpx_client = httpx.Client

    def local_client(*args, **kwargs):
        assert kwargs["trust_env"] is False and kwargs["follow_redirects"] is False
        return httpx_client(*args, **kwargs, transport=httpx.MockTransport(mock_http))

    monkeypatch.setattr(socket.socket, "connect", interdit)
    monkeypatch.setattr(httpx, "Client", local_client)
    config = LLMConfig(base_url="http://localhost:11434/v1")
    assert ask_structured(LLMClient(config), "Consigne", "Question").citations[0].section == "Modèle"


def test_api_integree(monkeypatch, construire):
    pipeline, _ = construire(sortie())
    monkeypatch.setenv("RAG_ENABLED", "1")
    monkeypatch.setattr(main, "RagPipeline", lambda: pipeline)
    with TestClient(main.app) as client:
        assert client.get("/v1/rag/stats").json()["chunks"] == 1
        assert client.get("/health").json()["model_loaded"] is True
        assert client.post("/predict", json={"text": "Très satisfait de mon achat"}).status_code == 200
        assert client.post("/v1/rag/ask", json={"question": " ok "}).status_code == 422
        reponse = client.post("/v1/rag/ask", json={"question": "Quel montage ?", "tp": "tp6"})
        assert reponse.status_code == 200 and reponse.json()["hors_corpus"] is False


def test_api_rag_desactive(monkeypatch):
    monkeypatch.setenv("RAG_ENABLED", "0")
    with TestClient(main.app) as client:
        assert client.get("/v1/rag/stats").status_code == 503


def test_api_erreur_ollama(monkeypatch, construire):
    pipeline, modele = construire()
    monkeypatch.setenv("RAG_ENABLED", "1")

    def indisponible(*args, **kwargs):
        raise LLMError("configuration privée")

    monkeypatch.setattr(modele, "chat", indisponible)
    monkeypatch.setattr(main, "RagPipeline", lambda: pipeline)
    with TestClient(main.app) as client:
        reponse = client.post("/v1/rag/ask", json={"question": "Quel montage ?"})
        assert reponse.status_code == 503
        assert "configuration privée" not in reponse.text


def test_chroma_persistant_sans_doublons(tmp_path):
    pytest.importorskip("chromadb")
    index = ChromaIndex(tmp_path, "vecteurs-test")
    a, = decouper("# Port\nLe port local.", "TP6_test.md")
    b, = decouper("# Index\nLes vecteurs stockés.", "TP7_test.md")
    for _ in range(2):
        index.sync([a, b], [[1.0, 0.0], [0.0, 1.0]])
    assert index.count() == 2
    assert ChromaIndex(tmp_path, "vecteurs-test").search([1.0, 0.0], k=4, tp="TP7")[0].source == b.source
    assert index.search([1.0, 0.0], k=4, tp="TP99") == []
    index.sync([a], [[1.0, 0.0]])
    assert index.count() == 1
    with pytest.raises(ValueError):
        ChromaIndex(tmp_path, "autre-modele")
    assert ChromaIndex(tmp_path, "autre-modele", vider=True).count() == 0
