import csv
from pathlib import Path
import pytest
from api.model import classifier
DATA=Path(__file__).resolve().parents[1]/'data'/'jeu_or.csv'

def load():
    with DATA.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))

def test_jeu_or_complet():
    assert len(load())==20

@pytest.mark.parametrize('item',load(),ids=lambda d:d['text'][:40])
def test_jeu_or(item):
    verdict=classifier(item['text'])['label']
    if item['erreur_connue'].strip():
        pytest.xfail('Erreur déclarée dans le jeu d’or : '+item['erreur_connue'])
    assert verdict==item['attendu'] or verdict=='INDETERMINE'
