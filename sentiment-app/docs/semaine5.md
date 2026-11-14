# TP5 — Trois réponses

**Pourquoi l'interface n'importe-t-elle jamais le modèle ?** Elle communique uniquement avec l'API via `ui/client.py`. Le modèle et ses changements restent côté serveur ; l'interface et l'API sont découplées.

**Que faire quand le modèle hésite ?** La page affiche « Je ne sais pas : à faire vérifier par un humain » et la confiance associée. Cette abstention est préférable à un verdict affirmatif ou négatif peu fiable.

**Que voit l'utilisateur quand l'API tombe ?** Le client transforme l'erreur de connexion en « API injoignable : lancez d'abord uvicorn api.main:app ». Le statut en haut de la page reflète aussi l'indisponibilité. Un texte vide produit un avertissement clair et un fichier CSV produit un tableau de verdicts, un bilan et un bouton de téléchargement.
