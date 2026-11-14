# TP4 — Qualité et seuil d'abstention

## Contrat d'entrée
`api/schemas.py` refuse une chaîne de longueur nulle, les chaînes blanches et les chaînes de plus de 2 000 caractères. Les tests vérifient la réponse HTTP 422 et la structure du champ `detail`. Avec Hypothesis installé, deux propriétés vérifient les textes non blancs et les espaces.

## Abstention
Dans `api/model.py`, `SEUIL_ABSTENTION = 0.60` ; les prédictions sous ce seuil sont renvoyées comme `INDETERMINE`, en conservant la confiance. Le compromis couverture/précision peut être étudié avec `python src/courbe_seuil.py`.

## Jeu d'or
`data/jeu_or.csv` présente vingt avis distincts des phrases de démonstration, dont négations, ironie et avis mitigés. Les quatre erreurs constatées sur les données synthétiques sont déclarées dans `erreur_connue` et les tests les affichent en xfailed. Il faut remplacer ces exemples par **dix avis écrits par chaque membre** avant un rendu noté, sans dissimuler les erreurs.

## Intégration et mesures observées dans cet environnement
Les tests couvrent le démarrage normal, le démarrage sans modèle, l'erreur 503 quand le modèle n'est plus disponible et l'erreur 500 qui ne révèle pas le message interne. Tests observés : 42 passed, 4 xfailed ; couverture de `api/` : 100 % sur les scénarios testés. `ruff`, `mypy`, `pre-commit` et la CI n'ont pas pu être exécutés ou validés ici. Les résultats du kit officiel (83 passed/2 xfailed) ne sont pas applicables à cette reconstruction.
