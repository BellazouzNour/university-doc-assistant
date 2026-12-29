"""Generation: build the prompt and query the LLM."""
import ollama

LLM_MODEL = "qwen3.5:4b"
REFUSAL = "Information non disponible dans les documents fournis."

# Written in French because the corpus and the answers are in French
SYSTEM_PROMPT = f"""Tu es l'assistant documentaire de l'Université X.
Règles :
1. Réponds uniquement à partir des passages fournis, sans rien inventer.
2. Cite après chaque affirmation le numéro du passage qui la contient, par exemple [1].
3. Vérifie que les passages donnent exactement l'information demandée. Un passage sur un sujet voisin ne suffit pas. Dans ce cas, réponds exactement : {REFUSAL}
4. Donne une réponse complète : inclus les conditions, les exceptions, les documents exigés et les démarches à faire.
5. Si une note de service modifie la règle demandée, applique-la. Sinon, n'en parle pas.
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

