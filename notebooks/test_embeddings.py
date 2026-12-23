from src.chunking import split_document
from src.embeddings import embed_passages, embed_query
from src.loading import load_documents

chunks = [c for d in load_documents("data/corpus") for c in split_document(d)]
vectors = embed_passages(chunks)
print(vectors.shape)

scores = vectors @ embed_query("Puis-je m'inscrire en retard ?")
for i in scores.argsort()[::-1][:5]:
    print(round(float(scores[i]), 3), chunks[i].metadata["filename"], chunks[i].metadata["section"])