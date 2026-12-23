"""Step 4: vector store."""
import chromadb

from src.chunking import Chunk, split_document
from src.embeddings import embed_passages
from src.loading import load_documents

DB_DIR = "chroma_db"
COLLECTION_NAME = "university"


def get_client():
    return chromadb.PersistentClient(path=DB_DIR)


def build_index(chunks: list[Chunk]) -> int:
    """(Re)create the collection and store every chunk."""
    client = get_client()
    if COLLECTION_NAME in [c.name for c in client.list_collections()]:
        client.delete_collection(COLLECTION_NAME)
    collection = client.create_collection(
        COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
    )
    collection.add(
        ids=[f"chunk-{i}" for i in range(len(chunks))],
        documents=[c.text for c in chunks],
        metadatas=[c.metadata for c in chunks],
        embeddings=embed_passages(chunks).tolist(),
    )
    return collection.count()


if __name__ == "__main__":
    chunks = [c for d in load_documents("data/corpus") for c in split_document(d)]
    print(f"{build_index(chunks)} chunks indexed")