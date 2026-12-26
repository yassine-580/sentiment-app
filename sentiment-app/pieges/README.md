# Vérifier la gestion des documents non fiables

Le test `test_commentaires_html` vérifie le retrait d'un marqueur caché dans un commentaire HTML. `test_passages_transmis_comme_donnees` vérifie que les passages restent des données JSON dans le message utilisateur. `test_citations_fabriquees` vérifie l'abstention quand la réponse ne fournit aucun extrait vérifiable.

Le nettoyage HTML ne modifie pas le texte visible. Vérifier la provenance d'un document avant de l'ajouter au dossier du corpus. La validation des citations vérifie les extraits, tandis que la pertinence de la réponse se mesure avec le jeu d'évaluation.
