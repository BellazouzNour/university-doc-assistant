"""Generation: build the prompt and query the LLM."""
import ollama

LLM_MODEL = "qwen3.5:4b"
REFUSAL = "Information non disponible dans les documents fournis."

# Written in French because the corpus and the answers are in French
SYSTEM_PROMPT = f"""Tu es l'assistant documentaire de l'Université X.
Règles :
1. Réponds uniquement à partir des passages fournis, sans rien inventer.
2. Cite les passages utilisés par leur numéro, par exemple [1].
3. Si les passages ne permettent pas de répondre, réponds exactement : {REFUSAL}
4. Si un passage récent (note de service) modifie une règle, applique-le et signale-le.
Réponds en français, de façon courte."""


def build_context(passages: list[dict]) -> str:
    blocks = []
    for i, p in enumerate(passages, 1):
        m = p["metadata"]
        header = f"[{i}] {m['titre']} - {m['section']} (publié le {m['date_publication']})"
        blocks.append(f"{header}\n{p['text']}")
    return "\n\n".join(blocks)


def generate(question: str, passages: list[dict]) -> str:
    prompt = f"Passages :\n{build_context(passages)}\n\nQuestion : {question}"
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        think=False,
        options={"temperature": 0},
    )
    return response["message"]["content"].strip()