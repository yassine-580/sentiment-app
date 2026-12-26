"""API FastAPI de classification des avis."""
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

from api import model
from api.rag_router import router as rag_router
from api.schemas import AvisEntree, AvisSortie
from rag.config import ROOT
from rag.generate import RagPipeline
from src import predict as prediction


@asynccontextmanager
async def lifespan(app: FastAPI):
    model.load_model()
    load_dotenv(ROOT / ".env")
    app.state.rag = RagPipeline() if os.getenv("RAG_ENABLED") == "1" else None
    app.state.model_ready = True
    try:
        yield
    finally:
        app.state.model_ready = False
        app.state.rag = None


app = FastAPI(title="Analyse de sentiment", version="1.0", lifespan=lifespan)
app.include_router(rag_router)


@app.get("/")
def root():
    return {"message": "API analyse de sentiment", "docs": "/docs"}


@app.get("/health")
def health():
    return {
        "status": "OK",
        "model": f"tfidf-logreg (TP2, models/{prediction.MODEL_PATH.name})",
        "model_loaded": getattr(app.state, "model_ready", False),
    }


@app.post("/predict", response_model=AvisSortie)
def predict_endpoint(body: AvisEntree):
    if not getattr(app.state, "model_ready", False):
        raise HTTPException(status_code=503, detail="Modèle non chargé")
    try:
        return model.classifier(body.text)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Erreur interne de prédiction") from exc
