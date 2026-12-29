from src.citations import fix_citations, unsupported_values
from src.generation import generate
from src.retrieval import search

for q in ["j'ai du retard a rendre le livre que j'ai empruntee, que dois je faire ? et aurais je une sonction ?",
          "quelles annees sont concernee par les stages ?",
          "combien dure un stage au minimum et au maximum ?"]:
    passages = search(q)
    reply = fix_citations(generate(q, passages), passages)
    print(f"\n{q}\nscore={passages[0]['score']:.3f}")
    print([p["metadata"]["section"] for p in passages])
    print(reply)
    print("unsupported:", unsupported_values(reply, passages, q))