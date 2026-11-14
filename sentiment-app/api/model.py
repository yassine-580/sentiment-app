"""Applique les règles métier et le seuil d'abstention."""
from typing import Literal, TypedDict
from src.predict import predict
SEUIL_ABSTENTION=0.60
class Verdict(TypedDict):
    label:Literal['POSITIVE','NEGATIVE','INDETERMINE']
    score:float
    text:str

def classifier(text:str)->Verdict:
    p=predict(text)
    label:Literal['POSITIVE','NEGATIVE','INDETERMINE']=(
        'INDETERMINE' if p['label']=='INDETERMINE' or p['score']<SEUIL_ABSTENTION else p['label'])
    return {'label':label,'score':p['score'],'text':p['text']}
