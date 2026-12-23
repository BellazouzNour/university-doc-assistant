# Assistant documentaire - Université X

Mini-projet de représentation de connaissance : répondre aux questions des étudiants
uniquement à partir d'un corpus officiel, avec citation des sources et refus
quand l'information est absente.

## Principe (RAG)
```mermaid
flowchart LR
  A[Documents] --> B[Préparation et découpage] --> C[Embeddings] --> D[(Index)]
  Q[Question] --> D --> L[LLM] --> R[Réponse + sources, ou refus]
```

## Avancement
- [ ] 0. Environnement et dépôt git
- [ ] 1. Chargement : `src/loading.py`
- [ ] 2. Prétraitement : `src/preprocessing.py`
- [ ] 3. Découpage : `src/chunking.py`
- [ ] 4. Embeddings : `src/embeddings.py`
- [ ] 5. Base vectorielle : `src/vector_store.py`
- [ ] 6. Recherche : `src/retrieval.py`
- [ ] 7. Génération : `src/generation.py`
- [ ] 8. Citations et refus : `src/pipeline.py`
- [ ] 9. Évaluation : `evaluate.py`
- [ ] 10. Interface `app.py`, rapport, vidéo

## Installation
```bash
python -m venv .venv
source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Organisation
`data/` corpus, `src/` code, `notebooks/` essais, `tests/` tests,
`docs/choix.md` justification des choix.
