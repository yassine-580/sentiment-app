"""Évaluation stockée par train.py sur un échantillon jamais vu à l'entraînement."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    d=json.loads((ROOT/'models'/'metrics.json').read_text(encoding='utf-8'))
    print('Source :',d['source'])
    print('F1 macro :',d['f1_macro'])
    print('Exactitude :',d['accuracy'])
    print('Matrice (NEGATIVE/POSITIVE) :',d['matrice_confusion'])
    print('NOTE : valeurs mesurées sur la démonstration recréée, pas le kit officiel.')
