"""Step 3: vector representation."""
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from src.chunking import Chunk

MODEL_NAME = "intfloat/multilingual-e5-small"


@lru_cache(maxsize=1)
def load_model() -> SentenceTransformer:
    """Load the model only once."""
    return SentenceTransformer(MODEL_NAME)


def embed_passages(chunks: list[Chunk]):
    # E5 models expect the "passage: " and "query: " prefixes
    texts = [
        f"passage: {c.metadata['titre']} - {c.metadata['section']}\n{c.text}"
        for c in chunks
    ]
    return load_model().encode(texts, normalize_embeddings=True)


def embed_query(question: str):
    return load_model().encode(f"query: {question}", normalize_embeddings=True)