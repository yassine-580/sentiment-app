# TP7 — Assistant de cours avec un RAG local

Yassine Benkassou · Développement et déploiement d’applications intelligentes

## Exécuter le TP sur Windows

Depuis `sentiment-app/`, dans PowerShell avec l’environnement Python du projet activé.

```powershell
python -m pip install -r requirements.txt
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements-rag.txt
ollama pull qwen2.5:3b
python -c "from sentence_transformers import SentenceTransformer as S; m=S('ibm-granite/granite-embedding-107m-multilingual'); print(m.get_sentence_embedding_dimension())"
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
Add-Content .env ""
Get-Content .env.rag.example | Add-Content .env
python verif_tp7.py
python -m src.train
python -m rag.ingest
python -m rag.ingest
uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Ajouter les paramètres RAG à `.env` une seule fois. Si Ollama n’est pas lancé, démarrer son application Windows ou lancer `ollama serve`. En cas de mémoire insuffisante, installer `llama3.2:1b` avec Ollama et modifier `LLM_MODEL`. Le TP7 tourne en dehors de Compose. On peut arrêter le Compose du TP6 avant de réutiliser son port 8000. Pour n’exposer que le RAG, lancer `uvicorn api.rag_main:app --host 127.0.0.1 --port 8000`.

Dans un deuxième terminal, depuis le projet.

```powershell
. .\outils_tp7.ps1
Get-RagStats
Ask-Rag "Quelle commande télécharge le modèle de langage Qwen ?" -Tp TP7 -Brut
Ask-Rag "Quelle est la capitale de l'Australie ?" -Brut
```

Les deux routes sont visibles dans Swagger à <http://127.0.0.1:8000/docs>. Le champ `llm_appele` indique si des passages ont franchi le seuil et `citations_rejetees` compte les extraits que le code n’a pas pu vérifier. Redémarrer l’API après ingestion ou modification de la configuration.

## Analyse et évaluation

```powershell
python -m scripts.t1_appel
python -m scripts.t2_json
python -m scripts.t3_similarites
python -m scripts.t5_recherche "Quelle commande télécharge le modèle de langage ?" TP7
python -m rag.eval --recherche
python -m rag.eval
python -m pytest -q tests/test_rag.py
```

Le corpus contient 14 passages répartis dans trois fiches de révision synthétisant les TP 5 à 7. Le jeu de 17 questions comprend 11 questions issues du corpus et 6 hors sujet. `--recherche` mesure le rappel et les scores extrêmes. L’évaluation complète mesure aussi la justesse des références, la présence des mots-clés et l’abstention. Si les scores du cours et hors corpus se chevauchent, choisir un seuil qui ne filtre pas les questions utiles sur cet échantillon, puis évaluer le rôle des citations et de la consigne. Le seuil utilisé est `0.63`. L’index encode le titre de section avec le texte du passage, tandis que les citations restent vérifiées à partir du texte original.

## Résultats vérifiés

Sur le runner Ubuntu, la suite complète compte **128 tests réussis**, 5 ignorés et 4 échecs attendus. Les tests incluent la persistance d’un index Chroma réel et la correction d’une citation lors de la seconde tentative. Granite produit des embeddings de 384 dimensions. Deux ingestions successives aboutissent à 14 passages, sans troncature à l’encodage.

| Indicateur | Première mesure | Après correction | Cible du TP |
| --- | ---: | ---: | ---: |
| Rappel@4 sur les questions du cours | 10/11 (90,9 %) | 11/11 (100 %) | — |
| Exactitude des citations | 8/11 (72,7 %) | 11/11 (100 %) | 80 % |
| Fidélité aux mots-clés | 7/11 (63,6 %) | 10/11 (90,9 %) | 70 % |
| Abstention hors corpus | 6/6 (100 %) | 6/6 (100 %) | 80 % |

Le plus petit score de tête pour une question du cours vaut `0,6928` et le plus grand score hors corpus vaut `0,5817`. Sur ce jeu, le seuil de `0,63` laisse les 11 questions du cours atteindre Ollama et filtre les 6 questions hors corpus. La réponse sur le modèle monté donne son chemin `/models`, mais omet la mention « lecture seule ». [Journal GitHub Actions](https://github.com/yassine-580/sentiment-app/actions/runs/51931820027/job/160562333087).


## Questions

1. **Modèle local.** Le téléchargement initial utilise Internet. Ensuite le client pointe vers une adresse de boucle locale, désactive les proxys et les redirections, et lit les embeddings depuis le cache. Un service hébergé recevrait les requêtes et les passages transmis, avec une politique et un lieu de traitement propres au prestataire.
2. **JSON.** Pydantic vérifie la forme, les champs obligatoires, les bornes et la cohérence de l’abstention. La seconde tentative reçoit les erreurs de validation JSON ou une demande de corriger les citations si aucune n’est vérifiable. Limiter à deux tentatives borne leur coût et leur latence.
3. **Seuil.** Une question hors corpus peut obtenir une forte similarité par le vocabulaire. Il faut mesurer le chevauchement des scores et contrôler aussi les extraits utilisés.
4. **Documents non fiables.** Les commentaires HTML sont retirés avant l’indexation. Le texte visible reste dans les documents et est présenté comme donnée au modèle. L’accès au corpus est limité aux documents approuvés. Le test défensif vérifie ces propriétés et le refus des citations fabriquées.
5. **Confidentialité.** Questions, extraits et vecteurs restent sur le poste. L’index Chroma est local et sa télémétrie désactivée. Les extraits sont vérifiés dans le code, mais une citation présente dans le texte peut être insuffisante pour étayer une affirmation.
