"""Step 2: chunking."""
import re
from dataclasses import dataclass

from src.loading import Document

MAX_SIZE = 800  # characters
MIN_SIZE = 300  # set to 0 to get one chunk per section


@dataclass
class Chunk:
    text: str
    metadata: dict


def split_long(text: str, max_size: int = MAX_SIZE) -> list[str]:
    """Group paragraphs into pieces of about max_size characters."""
    pieces, current = [], ""
    for paragraph in text.split("\n\n"):
        if current and len(current) + len(paragraph) > max_size:
            pieces.append(current.strip())
            current = ""
        current += paragraph + "\n\n"
    pieces.append(current.strip())
    return [p for p in pieces if p]


def merge_small(chunks: list[Chunk]) -> list[Chunk]:
    """Merge neighbouring sections of one document until MIN_SIZE is reached."""
    merged = []
    for chunk in chunks:
        title = chunk.metadata["section"]
        text = f"{title} : {chunk.text}"
        if merged and len(merged[-1].text) < MIN_SIZE and len(merged[-1].text) + len(text) <= MAX_SIZE:
            merged[-1].text += "\n\n" + text
            merged[-1].metadata["section"] += " + " + title
        else:
            merged.append(Chunk(text, dict(chunk.metadata)))
    # A short last chunk joins the previous one
    if len(merged) > 1 and len(merged[-1].text) < MIN_SIZE:
        if len(merged[-2].text) + len(merged[-1].text) <= MAX_SIZE:
            last = merged.pop()
            merged[-1].text += "\n\n" + last.text
            merged[-1].metadata["section"] += " + " + last.metadata["section"]
    return merged


def split_document(document: Document) -> list[Chunk]:
    """Cut a Markdown document into one or more chunks per section."""
    # parts = [preamble, heading, content, heading, content, ...]
    parts = re.split(r"^(#{1,6} .*)$", document.text, flags=re.MULTILINE)
    sections = [("", parts[0])] + list(zip(parts[1::2], parts[2::2]))

    chunks = []
    for heading, content in sections:
        if not heading.startswith("##"):  # skip the preamble and the document title
            continue
        section = heading.lstrip("# ").strip()
        for piece in split_long(content.strip()):
            metadata = {**document.metadata, "filename": document.filename, "section": section}
            chunks.append(Chunk(text=piece, metadata=metadata))
    return merge_small(chunks) if MIN_SIZE else chunks