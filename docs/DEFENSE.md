# Defense preparation

Final defense: **19 December 2026**, English, 5–7 minutes. Every team member
must speak. The presentation includes numbered slides and speaker notes.

## Speaking order

- Bobrovskij: slides 1–3, then the final source slide.
- Bozoyan: technology stack, RAG chain and RAGAS results.
- Epifanov: deployment, demonstration and implementation problems.

## Questions to prepare

**Why RAG?** It provides relevant source passages to the generator and lets the
user inspect evidence. It does not eliminate hallucinations.

**Why E5 prefixes?** E5 uses different `query:` and `passage:` prefixes for
asymmetric retrieval. Indexing and querying must use the same model.

**Why Qdrant?** It stores vectors with source metadata and performs similarity
search. Stable UUIDs make repeated uploads update existing chunks.

**What does similarity mean?** Cosine similarity ranks retrieved passages. It
is not an answer confidence probability.

**How was the system evaluated?** Twenty golden questions, actual generated
answers and retrieved contexts, five RAGAS metrics. Inspect individual rows,
not only the averages. A separate LLM judges the generator outputs.

**What are the limitations?** Small corpus, outdated or version-dependent
facts, imperfect word chunking, no reranking and no independent benchmark.

**Did you use LangChain?** The RAG request path uses Python functions. The
evaluation runner uses LangChain wrappers for the RAGAS judge and embeddings.

**What did each person do?** Epifanov: deployment and maintenance. Bozoyan:
core system and metrics. Bobrovskij: question set, metrics and presentations.
