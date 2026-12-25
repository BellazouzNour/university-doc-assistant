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


def answers_question(question: str, answer: str) -> bool:
    """Ask the LLM whether the answer gives the requested information."""
    prompt = (
        f"Question : {question}\nRéponse : {answer}\n\n"
        "Écris trois lignes :\n"
        "SUJET QUESTION : ce qui est demandé, en quelques mots\n"
        "SUJET REPONSE : ce dont parle la réponse, en quelques mots\n"
        "VERDICT : OUI si la réponse permet de répondre à la question, même par une "
        "règle générale, une limite ou une condition. NON si elle parle d'autre chose"
    )
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        think=False,
        options={"temperature": 0},
    )
    verdict = response["message"]["content"].upper().split("VERDICT")[-1]
    return "OUI" in verdict and "NON" not in verdict