# Terraria RAG System

A course project by **Bobrovskij K., Epifanov V., Bozoyan O.**, group **8I32**.
Ask questions about Terraria and inspect the Wiki passages behind each answer.

## Live demo

http://85.143.66.169:8502

Streamlit interface with Qdrant retrieval and optional OpenRouter generation.
Deployment verified on 12 December 2026. Availability depends on the team server.

## Architecture

```mermaid
flowchart LR
  W[Terraria Wiki] --> P[parser.py]
  P --> D[20 text files]
  D --> C[250-word chunks, 50-word overlap]
  C --> E[E5 passage embeddings]
  E --> Q[Qdrant cosine index]
  U[User question] --> V[E5 query embedding]
  V --> Q
  Q --> K[Top 5 passages]
  K --> L[OpenRouter LLM]
  U --> L
  L --> S[Answer with passage citations]
  K --> S
```

The deployed snapshot contains **392 chunks**. The server uses
`intfloat/multilingual-e5-base` and `openai/gpt-oss-120b`.
The portable default embedding model is `intfloat/multilingual-e5-small`.
Always use the same embedding model for indexing and querying. Use a new Qdrant
collection when changing models, even when vector dimensions happen to match.
This implementation uses Python functions directly, without LangChain in the RAG
request path. The earlier stack presentation describes planned technologies.

## Run with Docker

```bash
cp .env.example .env
# Set OPENROUTER_API_KEY in .env to enable generation.
docker compose up -d --build
docker compose exec app python source/indexer.py --batch-size 16
```

Open http://localhost:8501. The first run downloads the embedding model and may
take several minutes. Without a key, turn off generation and use retrieval mode.
Qdrant is bound to localhost on port 6333 and available internally as `qdrant`.
The Dockerfile installs CPU PyTorch to avoid unnecessary CUDA packages.

## Run locally

Python 3.11+ recommended.

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements-app.txt
docker compose up -d qdrant
python source/indexer.py --dataset dataset_raw --out index_store
streamlit run app.py
```

Export environment variables from `.env` before a local run. Streamlit does not
load that file automatically. For example, in PowerShell:
`$env:OPENROUTER_API_KEY = "your-key"`. Never commit a real key.
The original `requirements.txt` is an old environment snapshot. The maintained
application dependency list is `requirements-app.txt`.

## Commands and configuration

```bash
python source/parser.py
python source/indexer.py --chunk-size 250 --overlap 50 --batch-size 16
python source/search.py "How do I summon Duke Fishron?"
```

The parser collects the 20 configured Wiki pages. Committed text snapshots let
users reproduce indexing without scraping again. Check source licensing and
site access rules before redistributing or recollecting the dataset.

| Variable | Purpose | Default |
| --- | --- | --- |
| QDRANT_URL | Vector database endpoint | http://localhost:6333 |
| QDRANT_COLLECTION | Independent collection | terraria_chunks |
| QDRANT_API_KEY | Optional database credential | unset |
| EMBEDDING_MODEL | Index and query model | intfloat/multilingual-e5-small |
| OPENROUTER_API_KEY | Server-side generation key | unset |
| LLM_MODEL | OpenRouter generation model | mistralai/mistral-small-3.2-24b-instruct |
| RAGAS_MODEL | OpenRouter evaluation judge | openai/gpt-4o-mini |

## Evaluation

`evaluation/golden_set.json` contains the 20 questions from the original team
presentation, with reference answers drafted from the bundled Wiki snapshots.
Review the references, especially version-dependent recipes. The PDA and Biome
Key questions contain misleading premises, which the references explicitly fix.

Install `requirements-eval.txt`, configure an OpenRouter key, then run:

```bash
python evaluation/run_evaluation.py
```

The script saves actual generated answers, retrieved contexts, five RAGAS
metrics, CSV and an Excel workbook with per-question results, averages and run
metadata. The published scores in `evaluation/` use the original
`BASELINE_PROMPT`. The app now defaults to `SYSTEM_PROMPT` in
`source/generation.py`. New evaluations store the prompt, answers and reports
under `evaluation/runs/<prompt-hash>/` and resume from that directory's
`responses.json`. Remove that file only
when deliberately starting a fresh experiment. Keep a separate result directory
when changing models or retrieval settings.

Metrics: faithfulness, answer relevancy, context precision, context recall and
answer correctness. Scores are automated estimates on a small in-domain set.
A missing/NaN score means evaluation failed and must not be reported as zero.
No baseline comparison or broad benchmark claim is supported by this run.
Upload the final Excel workbook to the course Google Drive before submission.

## Repository structure

```text
app.py                       Streamlit interface
source/parser.py             Wiki collection
source/indexer.py            Word chunking and embedding upload
source/search.py             Qdrant retrieval
source/qdrant_store.py        Database operations and stable point IDs
source/generation.py          Grounded OpenRouter answer generation
dataset_raw/                 20 Wiki text snapshots
evaluation/                  Golden set, evaluation runner and results
docs/                        Deployment and defense notes
Presentations & Docs/        Original team slides
Dockerfile                   Portable CPU application image
docker-compose.yml           Independent app and Qdrant services
```

## Limitations

The corpus covers only 20 pages and can become outdated. Word-based chunks may
exceed E5's token limit for some inputs. Retrieved context may omit the answer.
There is no reranker, query rewriting, streaming response or conversation memory.
Citations identify retrieved passages and do not guarantee that each claim is
supported. Stable point IDs update existing chunks, but deleting source chunks
does not delete stale points automatically. Rebuild into a fresh collection
when the dataset or chunking scheme changes. This is a classroom demo, with no
user accounts or production traffic guarantees.

## Sources

- https://terraria.wiki.gg/ (individual source URL at the top of each text file)
- https://huggingface.co/intfloat/multilingual-e5-base
- https://huggingface.co/intfloat/multilingual-e5-small
- https://qdrant.tech/
- https://docs.streamlit.io/
- https://docs.ragas.io/
- https://openrouter.ai/docs
