# ADR 001 — Python runtime and deterministic world engine

Status: Proposed

## Context
The project must teach agentic engineering while remaining inexpensive, debuggable and independent of a particular provider or orchestration framework.

## Decision
Use Python 3.12+, uv, Pydantic and pytest. Begin with a scripted and a thin provider-independent adapter using the OpenAI-compatible Python SDK with the [OpenRouter gateway](010-openrouter-inference.md) and an explicit single-agent CLI. Add round-robin scheduling and the private FastAPI observer feed in 0.2. Pydantic AI is an optional replacement adapter if provider/tool glue justifies it; LangGraph OSS is proposed for the isolated read-only observer after the first replay, not the inhabitant runtime or a second simulation scheduler. The [DBOS pilot](009-durable-execution.md) must not leak into domain rules. Prefer a synchronous single-writer simulation loop initially; asynchronous I/O is optional, not a requirement. The world engine owns all state transitions. Models receive scoped observations and propose typed actions; the engine validates and commits them. No supervisor model controls social outcomes. A round is one scheduled decision per active inhabitant; environmental ticks follow configured simulation rounds, not wall-clock time.

## Alternatives
LangGraph or another framework from day one, agent framework controlling world state, game engine, concurrent unsynchronized agents.

## Consequences
More explicit orchestration code, but clear semantics and reproducible event replay. Framework comparisons can reuse the same engine. Model decisions are stochastic even with a deterministic engine; identical seeds do not guarantee identical LLM outputs.

## Validation
Scripted fake provider, deterministic fixtures, 18-turn smoke test, invalid action and wait tests, then a 120-turn real-model run.
