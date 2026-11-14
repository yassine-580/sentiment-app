import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
"""Mesure le compromis couverture/précision pour différents seuils."""
from pathlib import Path
import pandas as pd
from sklearn.model_selection import train_test_split
from src.predict import charger_modele
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    df=pd.read_csv(ROOT/'data'/'demo_reviews.csv')
    _,test=train_test_split(df,test_size=0.2,random_state=42,stratify=df.label)
    model=charger_modele()
    proba=model.predict_proba(test.text.tolist())
    labels=model.classes_
    print('Seuil | réponses | part | exactitude | erreurs | vers humain')
    for seuil in [0.50,0.55,0.60,0.65,0.70,0.75,0.80,0.90]:
        indices=proba.max(axis=1)>=seuil
        retenues=int(indices.sum())
        bonnes=sum(labels[int(x.argmax())]==attendu for x,attendu,garder in zip(proba,test.label,indices,strict=True) if garder)
        print(f'{seuil:.2f} | {retenues:3d} | {retenues/len(test):.1%} | '+
              (f'{bonnes/retenues:.3f}' if retenues else 'n/a')+
              f' | {retenues-bonnes} | {len(test)-retenues}')
