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
    agents/         # RetrieverAgent, EvidenceCriticAgent, SynthesizerAgent
    config/        # settings, dependency providers
    enums/          # AgentRole, ModelProvider, TaskComplexity, ToolName
    models/         # Pydantic schemas (Document, Chunk, AgentTrace, AgentContext, ...)
    repositories/    # Vector store access
    services/       # ingestion, retrieval, model routing, governance, orchestration
    controllers/     # FastAPI routes
    prompts/        # agent prompt templates
    utils/          # stateless helpers (e.g. text chunking)
  tests/
frontend/           # static SPA (no build step) served by the backend at "/"
  index.html         # ingest form + ask form + trace/answer display
  app.js             # fetch calls to /documents and /agents/query
  styles.css
```

## Status

This is a work in progress, built incrementally. So far:

- `/health` — service liveness.
- `/documents` (POST) — ingest a document: chunk it, embed each chunk, store it in the
  vector store.
- `/search` (GET `?q=`) — embed a query and return the top-k most similar chunks by
  cosine similarity.
- `/agents/query` (POST `{query, top_k}`) — runs the governed three-agent pipeline
  (retriever → evidence critic → synthesizer) end to end and returns a full `AgentTrace`:
  per-step model routing decision, latency, token estimates, tool calls, and the final
  citation-backed answer.

The embedding and vector-store layers are defined as abstract interfaces
(`EmbeddingService`, `VectorStoreRepository`) with a dependency-free default
implementation (a deterministic hashing embedding + an in-memory store), so the whole
project runs offline with no API keys or external services, while staying swappable for
a real embedding provider or vector database.

Each agent is a small class (`app/agents/`) with a declared `role`, `complexity`, and
`required_tools`. Tool access is enforced by a `ToolGatewayService`
(`app/services/tool_gateway_service.py`), an MCP-style tool gateway: agents don't call
services like `RetrievalService` directly, they call `tool_gateway.invoke(role, tool_name,
...)`, which authorizes the call against a per-role allow-list (`GovernanceService`,
raising `ToolAccessDeniedError` on anything outside the policy) *at the moment of
invocation* and dispatches to the registered handler. This makes governance a real
call-site boundary rather than a declarative check that could drift from what an agent
actually does — and it means the trace's `tool_calls` reflect tools an agent genuinely
invoked (tracked via `AgentContext.tool_calls`), not just the tools it declares it might
use. The `OrchestrationService` runs the agents in sequence and, per step: routes to a
model provider based on task complexity (`ModelRouterService` — low/medium/high
complexity map to haiku/sonnet/opus) *before* running the step, and passes that routed
model into the agent so the routing decision actually drives execution rather than being
a cosmetic trace field. Every step records a structured `AgentStepTrace` (latency,
estimated input/output tokens, actual tool calls).

The synthesizer's answer generation is behind an `LLMProvider` interface
(`app/services/llm_provider.py`), with two implementations selected automatically by
whether `ANTHROPIC_API_KEY` is set (`app/config/settings.py`, loaded from an optional
`.env`):

- `ExtractiveLLMProvider` (default, no key) — composes a citation-backed answer directly
  from the surviving evidence chunks, no network call. Keeps the project fully runnable
  and testable offline.
- `AnthropicLLMProvider` (when a key is present) — calls the Claude API with the
  step's routed model (haiku/sonnet/opus map to real Claude model IDs), using a
  prompt template kept in `app/prompts/synthesizer_prompt.py`. If the API call fails
  for any reason, it degrades to the same extractive fallback rather than erroring the
  whole pipeline — the same graceful-degradation pattern a governed production system
  needs when a model provider is unavailable.

A minimal static SPA (`frontend/`, no build step — plain HTML/CSS/JS) is mounted by the
FastAPI app at `/`: a form to ingest a document, a form to ask a question, and a live
render of the returned `AgentTrace` (per-step model, latency, tokens, tool calls) plus the
final answer. The frontend is served by the same process as the API (`StaticFiles` mounted
last, after the API routers, so it never shadows `/health`, `/documents`, `/search`, or
`/agents/query`) — no separate server or CORS setup needed.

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

Then visit `http://localhost:8000/` for the UI, or `http://localhost:8000/health` for a
liveness check.

To have the synthesizer call the real Claude API instead of the offline extractive
fallback, copy `backend/.env.example` to `backend/.env` and set `ANTHROPIC_API_KEY`. This
is entirely optional — everything above runs and is tested without it.

Run tests with:

```bash
pytest
```
