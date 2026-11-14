"""API FastAPI avec chargement au démarrage et erreurs HTTP maîtrisées."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from api import model
from api.schemas import AvisEntree, AvisSortie
from src.predict import charger_modele

@asynccontextmanager
async def lifespan(app:FastAPI):
    charger_modele()  # démarre uniquement si le modèle est disponible
    app.state.model_ready=True
    yield

app=FastAPI(title='Analyse de sentiment',version='1.0',lifespan=lifespan)

@app.get('/')
def root():
    return {'message':'API analyse de sentiment','docs':'/docs'}

@app.get('/health')
def health():
    return {'status':'OK','model':'tfidf-logreg (TP2, models/sentiment.joblib)'}

@app.post('/predict',response_model=AvisSortie)
def predict_endpoint(body:AvisEntree):
    if not getattr(app.state,'model_ready',False):
        raise HTTPException(status_code=503,detail='Modèle non chargé')
    try:
        return model.classifier(body.text)
    except Exception as exc:
        raise HTTPException(status_code=500,detail='Erreur interne de prédiction') from exc
