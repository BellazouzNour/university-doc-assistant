# Technical decisions

| Step | Decision | Alternatives | Why |
|---|---|---|---|
| Loading | pathlib + csv + dataclass, UTF-8/UTF-16 detection | LangChain loaders, pandas | Few dependencies, headings preserved |
| Preprocessing | No separate step | Stemming, stop-word removal | Clean corpus; embedding models work on natural text |
| Chunking | By section, merged into 300-800 characters | One chunk per section, fixed size, sentences, semantic | Corpus guideline; fixes Q03 and Q04; titles can be cited |
| Embeddings | multilingual-e5-small | e5-large, bge-m3, Qwen3-Embedding, EmbeddingGemma, OpenAI, TF-IDF | Light, runs on CPU, built for retrieval |
| Embedded text | Title + section + content | Content only | "Dérogation" was missing from the top 3 without the title, ranked 1st with it |
| Vector store | Chroma, persistent, cosine | NumPy, FAISS, Qdrant | Stores text and metadata, no server; convenience rather than speed at this scale |
| Retrieval method | Dense, e5-small | BM25, hybrid (RRF), bge-m3 | Hit@2 26/26, against 22, 25 and 25 |
| Top k | 3 (4, then 2, then 3) | 2, 4 | With 2, four blind questions had the useful chunk ranked 3rd; 24 to 27.5 out of 34 |
| Refusal threshold | 0.81 | 0.83 | 0.83 rejected 3 valid questions |
| Prompt | Complete answers, notes only if relevant | First prompt | 30/31 vs 29/31 |
| LLM size | qwen3.5:4b | qwen3.5:2b | 2b about 7 s faster but 27.5/31 vs 30/31 |
| LLM verification | Rejected | Second LLM call | Accepted a trap and rejected a correct answer; 80% vs 90% |
| Citation numbers | Checked and fixed by code | Trust the LLM | Fixes a wrong source (N05) |
| Numbers and dates | Must appear in the cited passages | Trust the LLM | An end date of the academic year was invented |
| Prompt rule 6 (two-part questions) | Rejected | Keep the rule | 3.5/5 vs 4/5 and slower |