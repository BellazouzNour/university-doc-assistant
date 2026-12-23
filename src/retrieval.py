"""Retrieval: find the chunks closest to a question."""
from src.embeddings import embed_query
from src.vector_store import COLLECTION_NAME, get_client

TOP_K = 4


def search(question: str, k: int = TOP_K) -> list[dict]:
    """Return the k closest chunks, best first."""
    collection = get_client().get_collection(COLLECTION_NAME)
    result = collection.query(
        query_embeddings=[embed_query(question).tolist()], n_results=k
    )
    return [
        {"text": text, "metadata": metadata, "score": 1 - distance}  # cosine similarity
        for text, metadata, distance in zip(
            result["documents"][0], result["metadatas"][0], result["distances"][0]
        )
    ]