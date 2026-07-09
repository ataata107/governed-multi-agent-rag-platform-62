# Governed Multi-Agent RAG Platform

A small, end-to-end reference implementation of a **governed, observable, multi-agent
Retrieval-Augmented Generation (RAG) platform**.

The project explores a question that shows up whenever agentic AI moves from a notebook
into a real business system: *once you have multiple agents, multiple LLM providers, and a
knowledge base, how do you keep it fast, cheap, auditable, and safe?*

It is deliberately small (no infra dependencies required to run it), but every piece is
structured the way a production system would be:

- **Multi-agent orchestration** — a graph of cooperating agents (retriever → evidence
  critic → synthesizer) instead of one monolithic prompt.
- **RAG over a document store** — chunking, embedding, and vector retrieval with a
  pluggable vector store abstraction.
- **Model routing** — requests are routed to different LLM providers/models based on task
  complexity and cost, not hardcoded to one model.
- **Governance layer** — every tool an agent can call passes through a policy gate (an
  allow-list + audit log), modeled after MCP-style tool governance, so nothing runs
  ungoverned.
- **Observability** — every agent step emits a structured trace (latency, tokens, model
  used, tool calls) that can be inspected after the fact.
- **Web UI** — a minimal single-page UI to submit a question and watch the agent trace and
  final answer.

## Why this shape

Most "RAG demo" projects stop at "chunks go in, an answer comes out." The gap between that
and a system a business can actually run is: knowing *which* model answered, *why* it was
picked, *what* it was allowed to touch, and *how long/expensive* it was. This project keeps
the RAG core intentionally simple so that the orchestration/governance/observability layers
around it — the part that's actually hard to get right in production — are the focus.

## Architecture

```
                        ┌───────────────────────────┐
                        │        Web UI (SPA)       │
                        └─────────────┬─────────────┘
                                      │ REST
                        ┌─────────────▼─────────────┐
                        │   Controllers (FastAPI)    │
                        └─────────────┬─────────────┘
                                      │
                        ┌─────────────▼─────────────┐
                        │   Agent Orchestrator       │
                        │  (retriever → critic →     │
                        │   synthesizer graph)       │
                        └───┬───────────┬───────────┘
                            │           │
                ┌───────────▼──┐   ┌────▼────────────┐
                │ Model Router  │   │ Governance Gate  │
                │ (complexity/  │   │ (tool allow-list,│
                │  cost based)  │   │  audit log)      │
                └───────────────┘   └──────────────────┘
                            │
                ┌───────────▼───────────┐
                │  Retrieval Service     │
                │  (chunk + embed +      │
                │   vector search)       │
                └───────────┬───────────┘
                            │
                ┌───────────▼───────────┐
                │  Vector Store Repo     │
                └────────────────────────┘

Every agent step + tool call is recorded by the Observability layer as a structured trace.
```

## Project layout

```
backend/
  app/
    config/        # settings, model registry
    enums/          # AgentRole, ModelProvider, TaskComplexity, ToolName
    models/         # Pydantic schemas (Document, Chunk, AgentTrace, ...)
    repositories/    # Vector store access, trace storage
    services/       # ingestion, retrieval, routing, governance, orchestration
    controllers/     # FastAPI routes
    prompts/        # agent prompt templates
    utils/          # stateless helpers (e.g. text chunking)
  tests/
frontend/           # minimal static SPA (added in a later step)
```

## Status

This is a work in progress, built incrementally. So far:

- `/health` — service liveness.
- `/documents` (POST) — ingest a document: chunk it, embed each chunk, store it in the
  vector store.
- `/search` (GET `?q=`) — embed a query and return the top-k most similar chunks by
  cosine similarity.

The embedding and vector-store layers are defined as abstract interfaces
(`EmbeddingService`, `VectorStoreRepository`) with a dependency-free default
implementation (a deterministic hashing embedding + an in-memory store), so the whole
project runs offline with no API keys or external services, while staying swappable for
a real embedding provider or vector database. Multi-agent orchestration, model routing,
and governance sit on top of this retrieval core and are not wired up yet.

See `backend/` for the current implementation and `backend/tests` for what's verified
so far.

## Running the backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then visit `http://localhost:8000/health`.

Run tests with:

```bash
pytest
```
