# Pharmacie : alerte sur avis clients

## Besoin en une phrase

Repérer dans les avis les signalements qui demandent un suivi par l’équipe de la pharmacie.

## Utilisateur final

Le pharmacien responsable du suivi des avis confirme le niveau de priorité et décide des suites.

## Approche retenue

- [x] Règles métiers et validation humaine

## Justification

Les critères (b) vérifiabilité et (d) conséquence d’une erreur justifient la supervision humaine dans un domaine sensible.

## Données nécessaires et leur origine

Avis clients et règles de déclenchement validées par la pharmacie, avec retrait des identifiants au moment de constituer l’échantillon.

## Métrique de succès et seuil d'acceptation

Sur un jeu annoté manuellement, viser au moins 90 % de rappel pour les avis qui nécessitent un suivi.

## Conséquence d'une erreur et validation humaine prévue

Une alerte manquée peut retarder le traitement d’un signalement. Le pharmacien contrôle les avis ambigus avant de les classer.

## Risques éthiques ou de confidentialité

Un avis peut contenir des coordonnées ou des informations de santé. Anonymiser les exemples et limiter l’accès aux textes bruts.
