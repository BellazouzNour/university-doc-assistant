"""Quick tests that do not need the LLM."""
from src import pipeline
from src.chunking import MAX_SIZE, MIN_SIZE, split_document
from src.loading import load_documents, load_questions

CORPUS = "data/corpus"


def test_every_document_has_metadata():
    documents = load_documents(CORPUS)
    assert len(documents) == 10
    assert all(d.metadata for d in documents)


def test_chunk_sizes_follow_the_corpus_guideline():
    chunks = [c for d in load_documents(CORPUS) for c in split_document(d)]
    assert all(MIN_SIZE <= len(c.text) <= MAX_SIZE for c in chunks)


def test_questions_are_read():
    rows = load_questions(CORPUS)
    assert len(rows) == 15
    assert all(r["question"] for r in rows)


def fake_passages(score):
    metadata = {"filename": "a.md", "section": "s"}
    return [{"text": "t", "metadata": metadata, "score": score}]


def test_low_score_is_refused(monkeypatch):
    monkeypatch.setattr(pipeline, "search", lambda q: fake_passages(0.1))
    assert pipeline.answer("q")["answer"] == pipeline.REFUSAL


def test_a_citation_is_required(monkeypatch):
    monkeypatch.setattr(pipeline, "search", lambda q: fake_passages(0.9))
    monkeypatch.setattr(pipeline, "generate", lambda q, p: "Oui.")
    assert pipeline.answer("q")["answer"] == pipeline.REFUSAL
    monkeypatch.setattr(pipeline, "generate", lambda q, p: "Oui [1].")
    assert pipeline.answer("q")["sources"][0]["file"] == "a.md"
