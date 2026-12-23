# University Document Assistant

Knowledge representation mini-project: answer students' questions using only an
official corpus, cite the sources, and refuse when the information is missing.

## How it works (RAG)

```mermaid
flowchart LR
  A[Documents] --> B[Preprocessing and chunking] --> C[Embeddings] --> D[(Index)]
  Q[Question] --> D --> L[LLM] --> R[Answer + sources, or refusal]
```

## Roadmap

- [ ] 0. Environment and git repository
- [ ] 1. Loading: `src/loading.py`
- [ ] 2. Preprocessing: `src/preprocessing.py`
- [ ] 3. Chunking: `src/chunking.py`
- [ ] 4. Embeddings: `src/embeddings.py`
- [ ] 5. Vector store: `src/vector_store.py`
- [ ] 6. Retrieval: `src/retrieval.py`
- [ ] 7. Generation: `src/generation.py`
- [ ] 8. Citations and refusal: `src/pipeline.py`
- [ ] 9. Evaluation: `evaluate.py`
- [ ] 10. Interface `app.py`, report, demo video

## Setup

```bash
python -m venv Vrag
source Vrag/bin/activate      # Windows: Vrag\Scripts\activate
pip install -r requirements.txt
```

## Layout

`data/` corpus, `src/` code, `notebooks/` experiments, `tests/` tests,
`docs/decisions.md` rationale for technical choices.