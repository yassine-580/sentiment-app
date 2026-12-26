"""API FastAPI de classification des avis."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException

from api import model
from api.schemas import AvisEntree, AvisSortie
from src import predict as prediction


@asynccontextmanager
async def lifespan(app: FastAPI):
    model.load_model()
    app.state.model_ready = True
    try:
        yield
    finally:
        app.state.model_ready = False


app = FastAPI(title="Analyse de sentiment", version="1.0", lifespan=lifespan)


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
