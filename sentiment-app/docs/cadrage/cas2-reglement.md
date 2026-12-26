# Règlement : recherche de clauses

## Besoin en une phrase

Aider un agent à retrouver la clause applicable à une question sur le règlement interne.

## Utilisateur final

L’agent chargé des demandes internes relit la clause et transmet l’interprétation à la personne concernée.

## Approche retenue

- [x] Approche hybride recherche et règles

## Justification

Les critères (b) vérifiabilité et (c) coût par requête motivent une recherche contrôlée complétée par des règles explicites.

## Données nécessaires et leur origine

Dernière version approuvée du règlement et exemples de questions associés à leurs clauses de référence.

## Métrique de succès et seuil d'acceptation

Sur un jeu indépendant, retrouver la bonne clause parmi les trois premiers résultats dans au moins 90 % des cas.

## Conséquence d'une erreur et validation humaine prévue

Une clause incorrecte peut orienter une décision vers la mauvaise procédure. L’agent valide la version et le contexte de la clause.

## Risques éthiques ou de confidentialité

Le règlement peut être réservé au personnel. L’index doit respecter les droits d’accès au document source.
