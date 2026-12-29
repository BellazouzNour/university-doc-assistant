# Journal des choix techniques

To complete at every step (helps for the report).

| Step | Decision | Alternatives | Why |
|---|---|---|---|
| Loading | pathlib + csv + dataclass, UTF-8/UTF-16 detection | LangChain loaders, pandas | Few dependencies, headings preserved |
| Chunking | One chunk per section, 800 chars max | Fixed size, sentences, semantic | Sections are short and cover one topic each; their title can be cited |
| Embeddings | multilingual-e5-small | e5-large, bge-m3, Qwen3-Embedding, EmbeddingGemma, OpenAI, TF-IDF | Light, runs on CPU, built for retrieval |
| Embedded text | Title + section + content | Content only | "Dérogation" was missing from the top 3 without the title, ranked 1st with it |
| Vector store | Chroma, persistent, cosine | NumPy, FAISS, Qdrant | Stores text and metadata, no server; convenience rather than speed at this scale |
| Chunk size | Merge sections up to 300-800 chars | One chunk per section | Corpus guideline; fixes Q03 and Q04 |
| Top k | 2 | 4 | Same score, faster |
| Refusal threshold | 0.81 | 0.83 | 0.83 rejected 3 valid questions |
| Prompt | Complete answers, notes only if relevant | First prompt | 30/31 vs 29/31 |
| Retrieval method | Dense, e5-small | BM25, hybrid (RRF), bge-m3 | Hit@2 26/26, against 22, 25 and 25 |
| LLM size | qwen3.5:4b | qwen3.5:2b | 2b about 7 s faster but 27.5/31 vs 30/31 |
| Citation numbers | Checked and fixed by code | Trust the LLM | Fixes a wrong source (N05) |
| Numbers and dates | Must appear in the cited passages | Trust the LLM | An end date of the academic year was invented |
| Prompt rule 6 (two-part questions) | Rejected | | 3.5/5 vs 4/5 and slower |