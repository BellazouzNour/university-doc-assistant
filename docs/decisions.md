# Journal des choix techniques

À compléter à chaque étape (sert de base au rapport).

| Étape | Choix retenu | Alternatives | Pourquoi |
|---|---|---|---|
| Loading | pathlib + csv + dataclass, UTF-8/UTF-16 detection | LangChain loaders, pandas | Few dependencies, headings preserved |
| Chunking | One chunk per section, 800 chars max | Fixed size, sentences, semantic | Sections are short and cover one topic each; their title can be cited |
| Embeddings | multilingual-e5-small | e5-large, bge-m3, Qwen3-Embedding, EmbeddingGemma, OpenAI, TF-IDF | Light, runs on CPU, built for retrieval |
| Embedded text | Title + section + content | Content only | "Dérogation" was missing from the top 3 without the title, ranked 1st with it |
| Vector store | Chroma, persistent, cosine | NumPy, FAISS, Qdrant | Stores text and metadata, no server; convenience rather than speed at this scale |