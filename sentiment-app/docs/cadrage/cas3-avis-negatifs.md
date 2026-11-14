# Détection des avis négatifs

## Besoin
L'organisation souhaite répondre à un problème concret de lecture et de tri des contenus en conservant une trace des décisions.

## Utilisateurs
Les utilisateurs sont les opérateurs responsables du suivi, ainsi que les équipes qui vérifient les résultats et escaladent les cas incertains.

## Données
Les entrées proviennent de textes libres et de métadonnées documentées, avec une attention particulière à la qualité et aux limites du corpus.

## Approche retenue
- [x] Apprentissage supervisé

## Justification
Les critères (a) données étiquetées et (c) coût par requête rendent possible un modèle supervisé local et reproductible.

## Risques et limites
Les données ambiguës et les sorties erronées peuvent conduire à une mauvaise décision ; une vérification humaine est prévue pour les cas sensibles.

## Évaluation
On évaluera la fiabilité des réponses sur un échantillon indépendant, la qualité de l'explication et le taux d'erreur des cas difficiles.
