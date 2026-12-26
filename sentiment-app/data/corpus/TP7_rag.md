# TP7 — RAG local sur le cours

## Télécharger le modèle de langage

Ollama sert le modèle de langage sur le poste. La commande ollama pull qwen2.5:3b télécharge le modèle Qwen utilisé pour la génération. Si la mémoire est limitée, ollama pull llama3.2:1b permet d’installer un modèle plus léger. Régler ensuite LLM_MODEL sur le modèle choisi. L’adresse compatible OpenAI est http://127.0.0.1:11434/v1.

## Embeddings et découpage

Granite est utilisé sur CPU pour produire des embeddings multilingues normalisés. Le pipeline mesure la proximité entre deux vecteurs avec la similarité cosinus. Le découpage suit les titres Markdown puis utilise des fenêtres de 150 mots avec un chevauchement de 20 mots.

## Indexation persistante et filtre

ChromaDB stocke localement les vecteurs et les métadonnées dans data/chroma. Chaque passage possède un identifiant stable. python -m rag.ingest recrée ou met à jour les passages sans les dupliquer. Le filtre tp, par exemple TP6, limite les résultats à un travail pratique.

## Citations et abstention

Le modèle renvoie une réponse JSON validée par Pydantic. Pour vérifier une citation, le programme contrôle la source, la section et la présence de l’extrait dans les passages transmis. Lorsque les passages sont insuffisants ou que toutes les citations sont rejetées, il s’abstient. Le seuil de similarité réduit les appels, mais une similarité élevée ne garantit pas que la réponse se trouve dans le corpus.

## Évaluation du RAG

La commande python -m rag.eval --recherche mesure le rappel des passages sans faire appel au modèle de langage. L’évaluation complète mesure aussi la présence des mots-clés, l’exactitude des références et l’abstention sur les questions hors corpus. Comparer les scores des questions du cours et des questions hors corpus avant de régler RAG_SEUIL.

## Protection des documents

L’ingestion retire les commentaires HTML par défaut. Le contenu Markdown est traité comme une donnée dans la consigne. Le modèle ne reçoit aucun outil et ne peut consulter que les passages sélectionnés. Le runtime du RAG utilise uniquement Ollama sur la boucle locale et les embeddings disponibles dans le cache.
