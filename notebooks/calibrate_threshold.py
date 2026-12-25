from src.loading import load_questions
from src.retrieval import search

rows = [
    r
    for name in ("questions_test.csv", "questions_extra.csv")
    for r in load_questions("data/corpus", name)
]
scored = sorted(
    (search(r["question"], 1)[0]["score"], r["question_id"], r["type"]) for r in rows
)
for score, qid, kind in scored:
    print(f"{score:.3f} {qid} {kind}")