"""Pipeline: retrieval, generation, citation check and refusal."""
import re
import time

from src.generation import REFUSAL, generate
from src.retrieval import search
from src.citations import fix_citations, unsupported_values

MIN_SCORE = 0.81  # only rejects obvious off-topic; the LLM handles the rest


def answer(question: str) -> dict:
    start = time.perf_counter()
    passages = search(question)
    retrieval_time = time.perf_counter() - start

    text, sources = REFUSAL, []
    if passages and passages[0]["score"] >= MIN_SCORE:
        reply = fix_citations(generate(question, passages), passages)
        cited = {int(n) for g in re.findall(r"\[([\d,\s]+)\]", reply) for n in re.findall(r"\d+", g)}
        found = [
            {"number": i, "file": p["metadata"]["filename"],
             "section": p["metadata"]["section"], "excerpt": p["text"]}
            for i, p in enumerate(passages, 1) if i in cited
        ]
        used = [p for i, p in enumerate(passages, 1) if i in cited]
        refused = "information non disponible" in reply.lower()
        if found and not refused and not unsupported_values(reply, used, question):
            text, sources = reply, found

    return {
        "answer": text,
        "sources": sources,
        "retrieval_time": retrieval_time,
        "total_time": time.perf_counter() - start,
    }


if __name__ == "__main__":
    result = answer(input("Question : "))
    print(f"\n{result['answer']}")
    for s in result["sources"]:
        print(f"\n[{s['number']}] {s['file']} - {s['section']}\n{s['excerpt']}")
    print(f"\nTime: {result['total_time']:.1f}s (retrieval {result['retrieval_time']:.2f}s)")