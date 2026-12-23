"""Step 2: chunking."""
import re
from dataclasses import dataclass

from src.loading import Document

MAX_SIZE = 800  # characters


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
    return chunks