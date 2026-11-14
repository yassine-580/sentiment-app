# TP3 — Réponses aux questions

**Pourquoi refuser de démarrer sans modèle ?** Le modèle est indispensable au service : un démarrage réussi pourrait faire croire que l'API est opérationnelle. Le chargement dans `lifespan` détecte immédiatement son absence. Le code 503 reste pertinent pour le cas où l'application a démarré, mais n'est plus prête.

**Le contrôle du texte vide est-il redondant ?** Le schéma Pydantic valide le contrat HTTP et renvoie un 422 structuré à l'utilisateur ; `predict()` vérifie indépendamment les appels Python hors de l'API. Ce double contrôle est intentionnel et protège deux frontières distinctes.
