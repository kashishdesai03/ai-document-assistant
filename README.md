# AI Document Assistant (RAG + Evals) — Demo Prototype

> Fresh demo prototype created on 2025-09-04. This repo illustrates the approach: ingestion → chunk/embeddings → vector search → LLM answer, with simple guardrails, evals, and CI.

## Features
- **Ingest PDFs / text** into a vector store (**FAISS** by default) with metadata.
- **Query** via semantic retrieval + answer synthesis (OpenAI chat; optional **LangChain**).
- **Guardrails & Safety:** basic PII redaction, OpenAI moderation check, JSON-schema validation.
- **Evals:** golden-set runner + HTTP eval harness hitting the live API.
- **API:** FastAPI endpoints — `/health`, `/ingest`, `/query`, `/query/advanced`, `/search`, `/sources/{idx}`.
- **Observability:** timing logs; optional **OpenTelemetry** exporter via `OTEL_EXPORTER_OTLP_ENDPOINT`.
- **CI:** GitHub Actions smoke-test.
- **Deploy:** Docker + example **Cloud Run** notes.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# add OPENAI_API_KEY=... (and optional flags below)

uvicorn backend.app:app --reload
```

### Ingest a document
```bash
curl -X POST "http://127.0.0.1:8000/ingest" \
  -F "file=@samples/sample.txt" \
  -F "doctype=policy" -F "version=1.0"
```

### Ask a question
```bash
curl -X POST "http://127.0.0.1:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question":"What does the document say about refunds?"}'
```

### Advanced (safety + optional LangChain)
```bash
# enable moderation + LC path
# in .env: USE_LANGCHAIN=true
curl -X POST "http://127.0.0.1:8000/query/advanced" \
  -H "Content-Type: application/json" \
  -d '{"question":"How do I cancel my subscription?"}'
```

### Run Evals
```bash
# Golden-set
python evals/eval.py --n 10
# Live-API eval
python evals/http_eval.py --base http://127.0.0.1:8000 --n 3
```

## Project Layout
```
ai-document-assistant/
  backend/
    app.py
    rag.py
    schemas.py
    guardrails.py
    moderation.py
    observability.py
    orchestrator_langchain.py
    store_faiss.py
    store_pinecone.py        # optional skeleton
  evals/
    eval.py
    http_eval.py
    golden_set.jsonl
  samples/
    sample.txt
  infra/
    cloudrun.md
  .github/workflows/ci.yml
  docker/Dockerfile
  requirements.txt
  .env.example
  .gitignore
  LICENSE
  README.md
```

## Optional Features
- `USE_LANGCHAIN=true` to switch answer synthesis to a simple LangChain chain.
- Set `OTEL_EXPORTER_OTLP_ENDPOINT` to export traces.
- Swap vector store by adapting `store_*` (Pinecone skeleton provided; pgvector is similar).
