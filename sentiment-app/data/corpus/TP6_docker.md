# TP6 — Déploiement avec Docker Compose

## Cache de construction

Copier le manifeste de dépendances, exécuter pip install, puis copier le code permet de réutiliser la couche d’installation lors d’un changement dans api/. Modifier requirements-api.txt invalide cette couche. Le Dockerfile final sépare la construction des dépendances de l’image d’exécution.

## Modèle en lecture seule

Docker Compose monte le dossier models en lecture seule à l’emplacement /models. Le fichier /models/sentiment.joblib reste sur l’hôte et l’API le lit au démarrage grâce au chemin MODEL_PATH. Sans ce fichier, l’application échoue au démarrage. Pour générer le modèle de démonstration, exécuter python -m src.train.

## État et réseau des services

Dans le réseau Compose, l’interface Streamlit appelle le serveur HTTP à l’adresse http://api:8000. La variable API_URL tient cette adresse. Le nom de service api est résolu par Compose. Le service ui attend son état service_healthy, vérifié via GET /health. Uvicorn écoute sur 0.0.0.0 dans le conteneur.

## Suivi des expériences

Le service MLflow est facultatif et appartient au profil tracking. La commande docker compose --profile tracking up -d mlflow démarre uniquement ce service. Le volume mlflow-data conserve la base SQLite et les artefacts après un arrêt normal.

## Paramètres d’exécution

Compose lit API_PORT, UI_PORT et UVICORN_LOG_LEVEL depuis l’environnement ou le fichier .env. Modifier le port publié ne demande pas de rebâtir les images. Le .dockerignore exclut .env, .venv et les poids du modèle du contexte Docker.
