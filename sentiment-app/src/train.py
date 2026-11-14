"""Entraîne et mesure un modèle de sentiment, sans fuite entre train et test."""
import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

ROOT=Path(__file__).resolve().parents[1]

def entrainer(source=None):
    chemin=Path(source) if source else ROOT/'data'/'demo_reviews.csv'
    if not chemin.exists():
        from src.make_demo import main
        main()
    df=pd.read_csv(chemin).dropna(subset=['text','label'])
    if not {'POSITIVE','NEGATIVE'}.issubset(set(df.label)):
        raise ValueError('Le jeu de données doit contenir POSITIVE et NEGATIVE')
    X_train,X_test,y_train,y_test=train_test_split(df.text.astype(str),df.label,test_size=0.2,
                                                     random_state=42,stratify=df.label)
    modele=Pipeline([('tfidf',TfidfVectorizer(ngram_range=(1,2),lowercase=True,
                                              strip_accents='unicode',min_df=1)),
                     ('logreg',LogisticRegression(max_iter=1500,random_state=42))])
    modele.fit(X_train,y_train)
    pred=modele.predict(X_test)
    classes=sorted(df.label.unique())
    metriques={'source':str(chemin.name),'n_avis':int(len(df)),
        'train_size':len(X_train),'test_size':len(X_test),
        'f1_macro':round(float(f1_score(y_test,pred,average='macro')),4),
        'accuracy':round(float(accuracy_score(y_test,pred)),4),
        'classes':classes,
        'matrice_confusion':confusion_matrix(y_test,pred,labels=classes).tolist(),
        'classification_report':classification_report(
            y_test,pred,labels=classes,output_dict=True,zero_division=0)}
    (ROOT/'models').mkdir(exist_ok=True)
    joblib.dump(modele,ROOT/'models'/'sentiment.joblib')
    (ROOT/'models'/'metrics.json').write_text(json.dumps(metriques,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f"Source : {chemin.name}, {len(df)} avis")
    print(f"F1 macro : {metriques['f1_macro']:.3f} | exactitude : {metriques['accuracy']:.3f}")
    print(f"Matrice de confusion ({', '.join(classes)}) :",metriques['matrice_confusion'])
    return metriques

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--csv',help='CSV avec colonnes text et label')
    parser.add_argument('--allocine',action='store_true',help='Requiert un CSV Allociné fourni séparément')
    args=parser.parse_args()
    if args.allocine and not args.csv:
        parser.error("L'accès au jeu Allociné n'est pas inclus. Utilisez --csv chemin/allocine.csv")
    entrainer(args.csv)
