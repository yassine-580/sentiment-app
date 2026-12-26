# TP5 — Interface de sentiment

## Communication avec l’API

L’interface Streamlit analyse les avis en envoyant leur texte à la route POST /predict. Elle utilise la variable API_URL pour choisir l’adresse du serveur HTTP. GET /health sert à afficher l’état de l’API et le modèle disponible.

## Abstention du classifieur

Un avis peut être positif, négatif ou indéterminé. Dans le projet, lorsque la confiance est inférieure à 0.60, le classifieur donne INDETERMINE et laisse le choix à un humain. Le score accompagne le verdict dans la réponse JSON.

## Avis en lot

Le fichier importé dans Streamlit doit être un CSV contenant une colonne text. Après l’analyse, l’interface ajoute le verdict et la confiance de chaque avis. La route de prédiction refuse un texte vide avec un statut HTTP 422.
