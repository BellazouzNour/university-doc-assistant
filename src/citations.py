"""Check that each cited passage matches its sentence, and fix wrong numbers."""
import re
import unicodedata

CITATION = re.compile(r"\[[\d,\s]+\]")


def words(text: str) -> set[str]:
    """Numbers and words longer than 3 letters, without accents."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return {w for w in re.findall(r"\w+", text) if len(w) > 3 or w.isdigit()}


def fix_citations(reply: str, passages: list[dict]) -> str:
    parts = re.split(r"((?<=[.!?])\s+)", reply)  # keep the separators
    for i, sentence in enumerate(parts):
        cited = [int(n) for g in CITATION.findall(sentence) for n in re.findall(r"\d+", g)]
        if not cited:
            continue
        claim = words(CITATION.sub("", sentence))
        overlap = {n: len(claim & words(p["text"])) for n, p in enumerate(passages, 1)}
        best = max(overlap, key=overlap.get)
        # Change only when another passage matches at least twice as well
        if 2 * max(overlap.get(n, 0) for n in cited) < overlap[best]:
            first = CITATION.search(sentence)
            rest = CITATION.sub("", sentence[first.end():])
            parts[i] = sentence[:first.start()] + f"[{best}]" + rest
    return "".join(parts)


MONTHS = "janvier|fevrier|mars|avril|mai|juin|juillet|aout|septembre|octobre|novembre|decembre"


def values(text: str) -> set[str]:
    """Numbers and dates ("30 juin") found in a text."""
    text = unicodedata.normalize("NFKD", CITATION.sub("", text).lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}\b)", "", text)  # 15 000 -> 15000
    text = re.sub(r"\b1er\b", "1", text)
    dates = {f"{int(d)} {m}" for d, m in re.findall(rf"\b(\d{{1,2}})\s+({MONTHS})\b", text)}
    return dates | {str(int(n)) for n in re.findall(r"\d+", text)}


def publication(passage: dict) -> str:
    """Publication date (YYYY-MM-DD) written as it would appear in an answer."""
    date = passage["metadata"].get("date_publication")
    if not date:
        return ""
    year, month, day = date.split("-")
    return f"{int(day)} {MONTHS.split('|')[int(month) - 1]} {year}"


def unsupported_values(reply: str, passages: list[dict], question: str) -> set[str]:
    """Numbers or dates of the reply that appear neither in the cited passages nor in the question."""
    support = values(question)
    for p in passages:
        support |= values(p["text"]) | values(publication(p))
    return values(reply) - support