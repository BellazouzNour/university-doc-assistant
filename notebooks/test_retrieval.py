from src.loading import load_questions
from src.retrieval import search

rows = load_questions("data/corpus")
for row in rows:
    question = row["question"]  # adapt if the column has another name
    print(f"\n{row['question_id']} [{row['type']}] {question} -> expected {row['source_attendue']}")
    for r in search(question):
        print(f"  {r['score']:.3f} {r['metadata']['filename']} | {r['metadata']['section']}")

in_scope = [r for r in rows if r["source_attendue"]]
for k in (1, 4):
    hits = sum(
        any(res["metadata"]["document_id"] in r["source_attendue"] for res in search(r["question"], k))
        for r in in_scope
    )
    print(f"Hit@{k}: {hits}/{len(in_scope)}")