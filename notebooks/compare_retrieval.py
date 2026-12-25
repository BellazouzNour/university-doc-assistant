import re
import time
import unicodedata

from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

from src.chunking import split_document
from src.loading import load_documents, load_questions

chunks = [c for d in load_documents("data/corpus") for c in split_document(d)]
texts = [f"{c.metadata['titre']} - {c.metadata['section']}\n{c.text}" for c in chunks]
rows = [r for f in ("questions_test.csv", "questions_extra.csv")
        for r in load_questions("data/corpus", f) if r["source_attendue"]]


def tokenize(text):
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return re.findall(r"\w+", text)


def order(scores):
    return sorted(range(len(chunks)), key=lambda i: -scores[i])


def dense(name, query_prefix="", passage_prefix=""):
    model = SentenceTransformer(name)
    vectors = model.encode([passage_prefix + t for t in texts], normalize_embeddings=True)
    return lambda q: order(vectors @ model.encode(query_prefix + q, normalize_embeddings=True))


bm25 = BM25Okapi([tokenize(t) for t in texts])
lexical = lambda q: order(bm25.get_scores(tokenize(q)))
e5 = dense("intfloat/multilingual-e5-small", "query: ", "passage: ")


def hybrid(q):
    scores = [0.0] * len(chunks)
    for ranking in (e5(q), lexical(q)):
        for rank, i in enumerate(ranking, 1):
            scores[i] += 1 / (60 + rank)
    return order(scores)


def is_hit(row, chunk):
    section = row.get("section_attendue") or ""
    return (chunk.metadata["document_id"] in row["source_attendue"]
            and section in chunk.metadata["section"])


methods = {"e5-small": e5, "bm25": lexical, "hybrid": hybrid, "bge-m3": dense("BAAI/bge-m3")}
for name, search in methods.items():
    start = time.perf_counter()
    rankings = [search(r["question"]) for r in rows]
    ms = 1000 * (time.perf_counter() - start) / len(rows)
    for k in (1, 2):
        hits = sum(any(is_hit(r, chunks[i]) for i in rank[:k]) for r, rank in zip(rows, rankings))
        print(f"{name:10} Hit@{k}: {hits}/{len(rows)}")
    print(f"{name:10} {ms:.0f} ms per question")