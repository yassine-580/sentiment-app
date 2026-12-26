# TP6 — Conteneuriser sentiment-app

Yassine Benkassou · Développement et déploiement d’applications intelligentes

## Mise en route

Depuis le dossier `sentiment-app/`, avec Docker Desktop démarré et l’environnement Python activé.

```powershell
python -m pip install -r requirements.txt -r requirements-api.txt
python -m src.train
Copy-Item .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/predict -Method Post -ContentType 'application/json' -Body '{"text":"Très satisfait de mon achat"}'
docker compose exec -T api id
docker compose down
```

L’API écoute sur <http://127.0.0.1:8000/docs> et Streamlit sur <http://127.0.0.1:8501>.
Si un port est pris, modifier `API_PORT` ou `UI_PORT` dans `.env`.
Le profil facultatif démarre avec `docker compose --profile tracking up -d mlflow` et expose MLflow sur <http://127.0.0.1:5000>. Sa base SQLite et ses artefacts résident dans le volume `mlflow-data`.

## Recette et mesures

```powershell
python scripts/smoke_test.py
python -m pytest -q tests/test_api.py tests/test_tp6_conformite.py
docker build -f etapes/Dockerfile.v1 -t sentiment-api:v1 .
docker build -f etapes/Dockerfile.v2 -t sentiment-api:v2 .
docker build -t sentiment-api:v3 .
docker image ls sentiment-api
docker history sentiment-api:v3
```

Pour chronométrer le cache, construire chaque version une première fois. Ajouter ensuite un commentaire temporaire dans `api/main.py`, mesurer le rebuild avec `Measure-Command` et inspecter la ligne `pip install` dans la sortie `--progress=plain`. Retirer le commentaire après la mesure. Refaire le test en modifiant le fichier de dépendances pour observer l’invalidation de sa couche.

| Vérification | Résultat observé |
| --- | --- |
| API, conformité Compose, intégration et client HTTP | 37 tests réussis |
| Réception Docker | 9/9, API et Streamlit en état healthy, UID 10001 |
| Rebuild après modification de `api/main.py` | 29,73 s pour v1, 1,23 s pour v2 et 0,44 s pour v3 |
| Couche `pip install` | Réexécutée pour v1 et marquée `CACHED` pour v2 et v3 |

Tailles affichées par `docker image ls` sur le runner Ubuntu.

| Version | Sur disque | Taille du contenu |
| --- | ---: | ---: |
| v1 | 791 Mo | 227 Mo |
| v2 | 611 Mo | 142 Mo |
| v3 | 628 Mo | 146 Mo |

[Journal GitHub Actions](https://github.com/yassine-580/sentiment-app/actions/runs/51929442605/job/160554881166).

## Questions

1. **Cache.** En v1, un changement du code modifie la couche `COPY . .` et invalide l’installation suivante. La v2 copie les dépendances avant le code, donc le même changement conserve la couche pip. Modifier `requirements-api.txt` invalide cette couche.
2. **Réseau.** Uvicorn écoute sur toutes les interfaces du conteneur pour recevoir les connexions sur le port publié. Sur le réseau Compose, Streamlit adresse l’API par le nom `api`; son propre `localhost` désigne le conteneur Streamlit.
3. **Construction multi-étapes.** La v3 occupe 17 Mo de plus sur disque que la v2. Elle ne transfère que l’environnement Python construit. Les paquets Python et leurs bibliothèques natives restent présents et peuvent dominer la taille finale. Le gain augmente quand le builder contient des compilateurs ou des en-têtes qui sont absents de l’image finale.
4. **Modèle en volume.** Le modèle peut être remplacé séparément et les images distribuées restent sans poids. Le déploiement doit en revanche fournir le fichier attendu et le contrôler séparément pour garantir une version reproductible. Une image incluant les poids convient à un déploiement autonome qui doit promouvoir l’application et son modèle comme une seule version.
5. **Contexte et secrets.** Envoyer tout le dossier ralentit le transfert au moteur et peut embarquer `.env` dans une couche. Les valeurs sensibles se fournissent à l’exécution via un secret de l’orchestrateur. Compose transmet ici uniquement les paramètres explicitement configurés et publie les ports sur l’interface locale.
