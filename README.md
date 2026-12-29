# University Document Assistant

A small RAG (Retrieval-Augmented Generation) assistant that answers students' questions
about a fictional university. It uses only the official documents, cites its sources,
and refuses to answer when the information is not available.

Knowledge representation mini-project. Questions and answers are in French.

## How it works

```mermaid
flowchart LR
  A[Markdown documents + metadata] --> B[Chunking] --> C[E5 embeddings] --> D[(Chroma)]
  Q[Question] --> D --> S{Score >= 0.81?}
  S -- no --> R[Refusal]
  S -- yes --> L[LLM] --> V{Valid citation?}
  V -- no --> R
  V -- yes --> O[Answer + sources + excerpts]
```

| Component | Choice |
|---|---|
| Chunking | By section, merged into 300-800 characters |
| Embeddings | `intfloat/multilingual-e5-small` (title + sections + text) |
| Vector store | Chroma, cosine similarity |
| Retrieved chunks | 2 |
| LLM | `qwen3.5:4b` with Ollama, runs locally on CPU |

## Setup

Requirements: Python 3.14 and [Ollama](https://ollama.com).

```bash
python -m venv Vrag
source Vrag/bin/activate        # Windows (Git Bash): source Vrag/Scripts/activate
pip install -r requirements.txt
ollama pull qwen3.5:4b
```

The first run also downloads the embedding model, so it needs an internet connection.

## Usage

Run all commands from the project root.

```bash
python -m src.vector_store      # build the index (again after any corpus or chunking change)
streamlit run app.py            # web interface
python -m src.pipeline          # single question in the terminal
python -m pytest                # tests (no LLM needed)
```

Evaluation, saved to `results/<name>.csv` (the `score` column is filled in by hand):

```bash
python evaluate.py my_run
python evaluate.py my_run_extra questions_extra.csv
```

## Project layout

| Path | Content |
|---|---|
| `data/corpus/` | Documents, metadata and test questions |
| `src/loading.py` | Loading of documents, metadata and questions |
| `src/chunking.py` | Section-based chunking |
| `src/embeddings.py` | Vector representation |
| `src/vector_store.py` | Chroma index |
| `src/retrieval.py` | Search |
| `src/generation.py` | Prompt and LLM call |
| `src/pipeline.py` | Citations, refusal and timing |
| `app.py` | Streamlit interface |
| `evaluate.py` | Evaluation runs |
| `notebooks/` | Experiment scripts (run with `python -m notebooks.<name>`) |
| `tests/` | Automated tests |
| `results/` | Scored evaluation files |
| `docs/decisions.md` | Technical choices and alternatives |

## Results

31 questions: the 15 provided ones and 16 written during the project.
Score per answer: 1 correct, 0.5 partial, 0 wrong. Each configuration was run once.

| Configuration (cumulative changes) | Score | Average time |
|---|---|---|
| One chunk per section, k=4, threshold 0.83 | 27.5/31 | ~22 s |
| Merged chunks | 26.5/31 | 25-37 s |
| Threshold 0.81 | 29/31 | ~36 s |
| k=2 | 29/31 | ~24 s |
| **Improved prompt (final)** | **30/31** | **~27 s** |
| Final with `qwen3.5:2b` (rejected) | 27.5/31 | ~20 s |

For comparison, the LLM alone scored 2.5/15 on the provided questions.

Retrieval alone, on the 26 answerable questions:

| Method | Hit@1 | Hit@2 |
|---|---|---|
| **e5-small** | 21 | **26** |
| BM25 | 17 | 22 |
| Hybrid (RRF) | 20 | 25 |
| bge-m3 | 23 | 25 |

## Limitations

- Vague or two-part questions can produce confused or incomplete answers, or an answer
  where it should have refused (for example, the dates of the academic year).
- The citation check verifies that a source is cited, not that it supports the answer.
- The threshold and prompt were tuned on the test questions, so the score is optimistic.
- No conversation memory: each question is handled on its own.
- Response time is high without a GPU.