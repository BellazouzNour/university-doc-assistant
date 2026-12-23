# Journal des choix techniques

À compléter à chaque étape (sert de base au rapport).

| Étape | Choix retenu | Alternatives | Pourquoi |
|---|---|---|---|
| Loading | pathlib + csv + dataclass, UTF-8/UTF-16 detection | LangChain loaders, pandas | Few dependencies, headings preserved |
| Chunking | One chunk per section, 800 chars max | Fixed size, sentences, semantic | Sections are short and cover one topic each; their title can be cited |