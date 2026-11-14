# sentiment-app

Paquet Python installable pour classifier un avis en français avec les étiquettes
`POSITIVE`, `NEGATIVE` ou `INDETERMINE`.

## Installation

Installez la roue produite à partir du dépôt :

```powershell
python -m pip install dist\sentiment_app-1.0.0-py3-none-any.whl
```

Le paquet inclut son modèle. Il n'a pas besoin du dépôt source ni de l'API FastAPI.
La version de scikit-learn est fixée à `1.6.1`, celle utilisée pour sérialiser le modèle.

## Utilisation Python

```python
from sentiment_app import predict

resultat = predict("heureux")
print(resultat)
```

Le résultat Python contient l'étiquette prédite et la confiance du modèle :

```text
{'label': 'POSITIVE', 'score': 0.6851}
```

Les prédictions POSITIVE ou NEGATIVE sous le seuil de confiance sont renvoyées comme
`INDETERMINE`. Les messages neutres peuvent également recevoir cette étiquette.

## Ligne de commande

```powershell
sentiment --json "heureux"
sentiment "Le colis est arrivé mardi matin"
```

La commande affiche les étiquettes en minuscules pour être lisible dans un terminal.
`--json` produit un objet JSON avec les champs `label` et `score`. Une entrée vide
renvoie un message d'erreur et un code de sortie non nul.

## Limites

Le modèle est entraîné sur un petit jeu de démonstration synthétique, et non sur un corpus
représentatif de tous les avis. Le score est une confiance estimée, pas une garantie de justesse.
Les formulations, domaines et mots absents des exemples d'entraînement peuvent être mal classés
ou renvoyés comme `INDETERMINE`. Utilisez un jeu de données représentatif et une évaluation
indépendante avant tout usage réel.
