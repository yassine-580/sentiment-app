import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import csv
from pathlib import Path
from collections import Counter
from api.model import classifier
p=Path(__file__).resolve().parents[1]/'data'/'jeu_or.csv'
with p.open(encoding='utf-8',newline='') as f:avis=list(csv.DictReader(f))
c=Counter()
for a in avis:
    pred=classifier(a['text'])['label']
    if pred=='INDETERMINE':c['abstentions']+=1
    elif pred==a['attendu']:c['justes']+=1
    elif a['erreur_connue']:c['erreurs_connues']+=1
    else:c['erreurs_non_declarees']+=1
print('Jeu d’or :',len(avis),'avis ;',dict(c))
