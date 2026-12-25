"""Run the test questions through the RAG and save answers and timings."""
import csv
import sys
from pathlib import Path

from src.loading import load_questions
from src.pipeline import answer

run_name = sys.argv[1] if len(sys.argv) > 1 else "run"
answer("test")  # warm-up: load the models before timing

results = []
questions_file = sys.argv[2] if len(sys.argv) > 2 else "questions_test.csv"
for row in load_questions("data/corpus", questions_file):
    print(row["question_id"])
    r = answer(row["question"])
    results.append({
        "id": row["question_id"],
        "question": row["question"],
        "expected": row["reponse_attendue"],
        "answer": r["answer"],
        "sources": " | ".join(f"{s['file']} - {s['section']}" for s in r["sources"]),
        "retrieval_s": round(r["retrieval_time"], 2),
        "total_s": round(r["total_time"], 1),
        "score": "",
    })

Path("results").mkdir(exist_ok=True)
with open(f"results/{run_name}.csv", "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=results[0].keys(), delimiter=";")
    writer.writeheader()
    writer.writerows(results)
print(f"Average time: {sum(r['total_s'] for r in results) / len(results):.1f}s")