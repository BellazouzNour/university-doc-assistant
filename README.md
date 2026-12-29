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
  S -- yes --> L[LLM] --> V{Valid citation, numbers and dates supported?}
  V -- no --> R
  V -- yes --> O[Answer + sources + excerpts]
```

| Component | Choice |
|---|---|
| Chunking | By section, merged into 300-800 characters |
| Embeddings | `intfloat/multilingual-e5-small` (title + sections + text) |
| Vector store | Chroma, cosine similarity |
| Retrieved chunks | 3 |
| LLM | `qwen3.5:4b` with Ollama, runs locally on CPU |
| Checks on answers | Wrong citation numbers are fixed; numbers and dates must appear in the cited passages |

## Setup

Requirements: Python 3.14 and [Ollama](https://ollama.com).

```bash
python -m venv Vrag
source Vrag/bin/activate        # Windows (Git Bash): source Vrag/Scripts/activate
pip install -r requirements.txt
ollama pull qwen3.5:4b
```

The LLM needs several GB of free RAM. The first run also downloads the embedding model, so it needs an internet connection.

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
| `src/citations.py` | Citation, number and date checks |
| `src/pipeline.py` | Citations, refusal and timing |
| `app.py` | Streamlit interface |
| `evaluate.py` | Evaluation runs |
| `notebooks/` | Experiment scripts (run with `python -m notebooks.<name>`) |
| `tests/` | Automated tests |
| `results/` | Scored evaluation files |
| `docs/decisions.md` | Technical choices and alternatives |

## Results

Score per answer: 1 correct, 0.5 partial, 0 wrong. Each configuration was run once.

**Blind test**: 34 questions written by the author without reusing the earlier lists,
run on the frozen system (tag `v1-blind`).

| Configuration | Score | Average time |
|---|---|---|
| Frozen system, k=2 (blind result) | **24/34 (71%)** | 30 s |
| k=3, chosen after analysing the blind errors | 27.5/34 (81%) | 35 s |

The second line is not a blind measure: the change was made by looking at these questions.

**Development questions** (15 provided and 16 written during the project):

| Configuration (cumulative changes) | Score | Average time |
|---|---|---|
| One chunk per section, k=4, threshold 0.83 | 27.5/31 | ~22 s |
| Merged chunks | 26.5/31 | 25-37 s |
| Threshold 0.81 | 29/31 | ~36 s |
| k=2 | 29/31 | ~24 s |
| Improved prompt | 30/31 | ~27 s |
| Citation check | 30.5/31 | ~30 s |
| **k=3 (final)** | **30.5/31** | **~29 s** |
| `qwen3.5:2b` instead of `4b`, k=2 (rejected) | 27.5/31 | ~20 s |

On 5 harder two-part or unanswerable questions, the final system scored 4.5/5 (5/5 with k=2).

The LLM alone scored 2.5/15 on the provided questions.

Retrieval alone, on the 26 answerable development questions:

| Method | Hit@1 | Hit@2 |
|---|---|---|
| **e5-small** | 21 | **26** |
| BM25 | 17 | 22 |
| Hybrid (RRF) | 20 | 25 |
| bge-m3 | 23 | 25 |

## Limitations

- Vague or two-part questions can produce incomplete answers, wrong refusals, or an answer
  where it should have refused (for example, where to find one's semester average).
- The checks cannot detect an unsupported statement without numbers, or a correct number
  applied to the wrong subject.
- The threshold, the prompt and k were tuned on test questions.
- No conversation memory: each question is handled on its own.
- Response time is high without a GPU.