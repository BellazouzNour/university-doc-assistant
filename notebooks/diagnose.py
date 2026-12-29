from src.citations import fix_citations, unsupported_values
from src.generation import generate
from src.loading import load_questions
from src.retrieval import search

rows = {r["question_id"]: r["question"]
        for r in load_questions("data/corpus", "questions_blind.csv")}

print("--- Retrieval: top 4 (only the first 2 reach the LLM) ---")
for qid in ["B02", "B08", "B23", "B20", "B24", "B25"]:
    print(qid, rows[qid])
    for p in search(rows[qid], 4):
        print(f"   {p['score']:.3f} {p['metadata']['section']}")

print("\n--- False refusals: raw LLM reply ---")
for qid in ["B20", "B24", "B25"]:
    passages = search(rows[qid])
    reply = fix_citations(generate(rows[qid], passages), passages)
    print(f"\n{qid}: {reply}")
    print("unsupported:", unsupported_values(reply, passages, rows[qid]))