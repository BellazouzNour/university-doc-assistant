"""Step 1: loading."""
import csv
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path


def normalize_name(name: str) -> str:
    """Normalize a file name so that accented names compare equal."""
    return unicodedata.normalize("NFC", Path(name.strip()).name)


def load_metadata(corpus_dir: str) -> dict[str, dict]:
    """Read metadata.csv and index it by file name."""
    path = Path(corpus_dir) / "metadata.csv"
    with path.open(encoding="utf-8-sig", newline="") as f:
        # Pick the delimiter that appears most often in the header
        delimiter = max(",;\t", key=f.readline().count)
        f.seek(0)  # go back to the start of the file
        rows = list(csv.DictReader(f, delimiter=delimiter))

    return {normalize_name(row["fichier"]): row for row in rows}


@dataclass
class Document:
    filename: str
    text: str
    metadata: dict = field(default_factory=dict)


def read_text(path: Path) -> str:
    """Read a text file encoded in UTF-8 or UTF-16."""
    raw = path.read_bytes()
    # A UTF-16 file starts with a byte order mark: FF FE or FE FF
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return raw.decode(encoding).replace("\r\n", "\n")


def load_documents(corpus_dir: str) -> list[Document]:
    """Read the documents and attach their metadata."""
    metadata = load_metadata(corpus_dir)
    documents = []
    for path in sorted(Path(corpus_dir).rglob("*.md")):
        name = normalize_name(path.name)
        documents.append(Document(
            filename=name,
            text=read_text(path),
            metadata=metadata.get(name, {}),
        ))
    return documents


def load_questions(corpus_dir: str, filename: str = "questions_test.csv") -> list[dict]:
    """Read questions_test.csv, repairing rows wrapped in quotes."""
    content = read_text(Path(corpus_dir) / filename)
    rows = []
    for line in content.splitlines():
        line = line.rstrip(";")  # remove the trailing semicolon
        if not line:
            continue
        fields = next(csv.reader([line]))
        if len(fields) == 1:  # the whole row was quoted: parse it a second time
            fields = next(csv.reader([fields[0]]))
        rows.append(fields)
    header, *data = rows
    return [dict(zip(header, fields)) for fields in data]