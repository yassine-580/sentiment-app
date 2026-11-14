"""Entrée unique pour la prédiction, avec chargement en cache."""
from functools import lru_cache
from pathlib import Path
from typing import Literal, TypedDict
import joblib

ROOT=Path(__file__).resolve().parents[1]
MODEL_PATH=ROOT/'models'/'sentiment.joblib'
class Prediction(TypedDict):
    label:Literal['POSITIVE','NEGATIVE','INDETERMINE']
    score:float
    text:str

@lru_cache(maxsize=1)
def charger_modele():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f'{MODEL_PATH} absent : lancez python src/train.py')
    return joblib.load(MODEL_PATH)

def predict(text:str)->Prediction:
    if not isinstance(text,str) or not text.strip():
        raise ValueError('texte vide')
    modele=charger_modele()
    probabilites=modele.predict_proba([text])[0]
    idx=int(probabilites.argmax())
    label=str(modele.classes_[idx])
    if label not in {'POSITIVE','NEGATIVE','INDETERMINE'}:
        raise RuntimeError('Etiquette de modèle inconnue')
    return {'label':label,'score':round(float(probabilites[idx]),4),'text':text}
