# sentiment-app

Application Python d'analyse du sentiment d'avis clients. Le code du projet se trouve dans [`sentiment-app/`](./sentiment-app/).

L'application classe les avis comme positifs ou négatifs et peut répondre **indéterminé** lorsqu'elle n'est pas assez sûre. Elle comprend une API FastAPI, une interface Streamlit et une commande en ligne de commande.

## Démarrer en local

Depuis la racine du dépôt, ouvrez PowerShell :

```powershell
cd sentiment-app
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python src/make_demo.py
python src/train.py
```

Lancer ensuite l'API dans un terminal :

```powershell
uvicorn api.main:app --reload
```

Puis, dans un autre terminal activé :

```powershell
streamlit run ui/app.py
```

L'API est disponible à <http://localhost:8000/docs> et l'interface à <http://localhost:8501>.

## Commande `sentiment` et installateur Windows

Le guide de création et d'utilisation du paquet Python est dans [`sentiment-app/README-PAQUET.md`](./sentiment-app/README-PAQUET.md). Sous Windows, l'installateur autonome se construit avec Inno Setup :

```powershell
cd sentiment-app
powershell -ExecutionPolicy Bypass -File installateur\build_installateur.ps1
```

Les fichiers `.exe` et les distributions `dist/` ne sont pas suivis dans ce dépôt; ils sont destinés aux pièces jointes d'une release.

## Tests

Depuis le dossier `sentiment-app/` :

```powershell
python -m pytest -q
```

Consultez le [README du projet](./sentiment-app/README.md) pour les détails sur l'entraînement, l'évaluation et les limites du modèle.

## Travaux pratiques 6 et 7

- [TP6 — Docker et Compose](./sentiment-app/docs/RAPPORT_TP6.md)
- [TP7 — RAG local avec Ollama et ChromaDB](./sentiment-app/docs/RAPPORT_TP7.md)
