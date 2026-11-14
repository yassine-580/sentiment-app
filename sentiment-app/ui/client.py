"""Client HTTP indépendant de Streamlit et du modèle."""
import os
from dataclasses import dataclass
import httpx

API_URL=os.getenv('API_URL','http://127.0.0.1:8000')
REFUS='Texte refusé : vide, fait d’espaces, ou de plus de 2000 caractères'
SANS_MODELE='Modèle non chargé'
INJOIGNABLE='API injoignable : lancez d’abord uvicorn api.main:app'
VERDICTS={'POSITIVE':'Avis positif','NEGATIVE':'Avis négatif',
          'INDETERMINE':'Je ne sais pas : à faire vérifier par un humain'}
@dataclass
class Reponse:
    ok:bool
    label:str|None=None
    score:float|None=None
    message:str=''

def creer_session()->httpx.Client:
    return httpx.Client(base_url=API_URL,timeout=10)

def sante(session)->Reponse:
    try:
        r=session.get('/health')
        if r.status_code==200:
            return Reponse(True,message=r.json().get('model','modèle inconnu'))
        return Reponse(False,message=SANS_MODELE if r.status_code==503 else f'API : {r.status_code}')
    except httpx.RequestError:
        return Reponse(False,message=INJOIGNABLE)

def predire(session,text:str)->Reponse:
    try:
        r=session.post('/predict',json={'text':text})
        if r.status_code==200:
            j=r.json()
            if j.get('label') not in VERDICTS:
                return Reponse(False,message='Réponse inconnue de l’API')
            return Reponse(True,label=j['label'],score=j['score'])
        if r.status_code==422:return Reponse(False,message=REFUS)
        if r.status_code==503:return Reponse(False,message=SANS_MODELE)
        return Reponse(False,message=f'Erreur interne de l’API ({r.status_code})')
    except httpx.RequestError:
        return Reponse(False,message=INJOIGNABLE)

def predire_lot(session,textes:list[str])->list[Reponse]:
    return [predire(session,t) for t in textes]

def resumer(reponses:list[Reponse])->dict[str,int]:
    d={}
    for r in reponses:
        k=r.label if r.ok and r.label else 'ERREUR'
        d[k]=d.get(k,0)+1
    return dict(sorted(d.items()))
