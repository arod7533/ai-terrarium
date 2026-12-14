# ADR 001 — Python runtime and deterministic world engine

Status: Proposed

## Context
The project must teach agentic engineering while remaining inexpensive, debuggable and independent of a particular provider or orchestration framework.

## Decision
Use Python 3.12+, uv, Pydantic and pytest. Begin with a thin native provider SDK adapter and explicit round-robin scheduler; add Pydantic AI as an interchangeable runtime after understanding the native loop. FastAPI provides local observation and administration. Prefer a synchronous single-writer simulation loop initially; asynchronous I/O is optional, not a requirement. The world engine owns all state transitions. Models receive scoped observations and propose typed actions; the engine validates and commits them. No supervisor model controls social outcomes. A round is one scheduled decision per active inhabitant; environmental ticks follow configured simulation rounds, not wall-clock time.

## Alternatives
LangGraph or another framework from day one, agent framework controlling world state, game engine, concurrent unsynchronized agents.

## Consequences
More explicit orchestration code, but clear semantics and reproducible event replay. Framework comparisons can reuse the same engine. Model decisions are stochastic even with a deterministic engine; identical seeds do not guarantee identical LLM outputs.

## Validation
Scripted fake provider, deterministic fixtures, 18-turn smoke test, invalid action and wait tests, then a 120-turn real-model run.
