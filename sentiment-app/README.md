# sentiment-app — TP1 à TP5

**Reconstruction autonome fondée sur le guide de rattrapage (octobre 2026).** Ce dépôt ne provient pas des ZIP officiels du cours : les résultats chiffrés ne sont pas directement comparables et le travail GitHub en binôme reste à accomplir sur votre dépôt.

## Démarrage (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python src/make_demo.py
python src/train.py
python src/evaluate.py
python src/bilan_jeu_or.py
python -m pytest -q --cov=api --cov-report=term-missing
```

Dans un premier terminal :
```powershell
uvicorn api.main:app --reload
```
API Swagger : http://localhost:8000/docs

Dans un deuxième terminal (environnement activé) :
```powershell
streamlit run ui/app.py
```
Interface : http://localhost:8501

## Organisation

- `src/` : génération de 435 avis (positifs, négatifs et neutres), entraînement, évaluation, prédiction, courbe du seuil et bilan.
- `api/` : endpoints FastAPI, schémas Pydantic, abstention.
- `ui/` : client HTTP et interface Streamlit (texte ou CSV).
- `tests/` : tests modèles, API, cas limites, intégration, jeu d’or et client.
- `docs/` : fiches de cadrage et comptes rendus.
- `.github/workflows/ci.yml` : pipeline automatisé à valider sur GitHub.

## Paquet Python (TP4)

Le paquet installable et sa commande `sentiment` sont documentés dans
[README-PAQUET.md](./README-PAQUET.md). Construire les distributions avec
`python -m build`, puis exécuter `python scripts/verifier_livrable.py` pour vérifier la roue
dans un environnement isolé.

Sur Windows, l’installateur autonome se construit avec
`powershell -ExecutionPolicy Bypass -File installateur\build_installateur.ps1`.
Il nécessite Inno Setup; `-SansCompilation` prépare et vérifie l’application sans créer le setup.

## Attention à l'évaluation

Le jeu de démonstration est **créé spécialement ici** et n'est pas celui des kits officiels. Il utilise des variantes d'une courte liste de phrases : un score de test élevé ne prouve donc pas une bonne généralisation. Il apprend trois sorties : `POSITIVE`, `NEGATIVE` et `INDETERMINE` (message neutre), avec abstention pour les prédictions binaires peu sûres. Les quatre erreurs franches sur le jeu d’or figurent explicitement dans sa colonne `erreur_connue` et sont signalées en `xfail`. Le jeu d'or est un **exemple technique** : pour la notation, chaque membre doit réellement écrire ses dix avis.

Cette archive ne contient volontairement pas de fichier `.joblib` : le modèle se réentraîne via `python src/train.py`. Le CSV Allociné n'est pas inclus ; pour un fichier compatible, utiliser `python src/train.py --csv chemin\avis.csv`. Les vérifications GitHub, le pre-commit et la CI nécessitent de les exécuter sur votre machine / dépôt.

## Binôme

| Membre | Nom | Contributions |
|---|---|---|
| A | À compléter | TP1–TP5 |
| B | À compléter | TP1–TP5 |

Chaque membre configure son identité Git et effectue personnellement ses commits ; il ne faut pas simuler de contributions.
