# Détection des avis négatifs

## Besoin en une phrase

Classer les avis clients pour aider le service après-vente à prioriser la lecture des retours négatifs.

## Utilisateur final

L’agent du service après-vente examine les avis classés négatifs ou indéterminés et décide du suivi.

## Approche retenue

- [x] Apprentissage supervisé

## Justification

Les critères (a) données étiquetées et (c) coût par requête rendent possible un modèle supervisé local et reproductible.

## Données nécessaires et leur origine

Avis clients annotés en positif, négatif ou indéterminé, répartis entre entraînement et test. Les identifiants clients sont retirés.

## Métrique de succès et seuil d'acceptation

Sur un jeu indépendant, viser un F1 macro d’au moins 0,80 et suivre séparément le rappel des avis négatifs.

## Conséquence d'une erreur et validation humaine prévue

Un avis négatif mal classé peut passer en fin de file. Un agent examine les avis indéterminés et les réclamations escaladées.

## Risques éthiques ou de confidentialité

Le modèle peut se tromper sur l’ironie ou les formulations rares. Auditer ces cas et éviter les décisions automatiques sur les clients.
