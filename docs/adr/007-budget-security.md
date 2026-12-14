# ADR 007 — Bounded inference and security

Status: Proposed

## Context
Unattended execution must not cause unbounded billing or grant agents access beyond synthetic simulation capabilities.

## Decision
Use one native low-cost provider SDK initially; Gemini 3.5 Flash-Lite is the first candidate to verify, not a binding provider choice. No LiteLLM proxy or silent fallback. Keep one application-owned authorization ledger for all paid calls, independent of workflow machinery. Central gateway enforces per-run and monthly call, token, estimated dollar and runtime budgets; count retries, observer, embeddings and reflections. Reserve a conservative maximum admission cost before every request and persist the dispatch marker; reconcile billed tokens from confirmed usage. Require defensible input/output/thinking bounds and current rate-card version. Pause without automatic resend or refund when dispatch or billing is uncertain. Start with automatic SDK retries disabled. Initial monthly target $20 and configurable $2 per five-generation run; no automatic budget increases. Keep secrets in deployment configuration, not prompts or exports. Agents receive no shell, browser, host filesystem, real accounts, live trading or general network tools. Use non-root containers, restricted mounts, scoped tool credentials and outbound destination restrictions where feasible. Treat all model output and notes as untrusted; validate schemas, permissions and display text safely. Separate admin, spectator and publisher capabilities. Emergency stop and backup recovery available locally.

## Alternatives
Unbounded API calls, local GPU inference from day one, direct public write endpoints, model-enforced authorization alone.

## Consequences
Some runs pause before planned duration. Provider billing, token accounting and pricing must be checked; an application estimate is not an absolute provider-side cap. Use provider-side limits where available. No model vendor or actual cost verified yet.

## Validation
Fake provider exceeds caps; no request when reservation fails; retry accounting; secret and cross-agent access tests; public exports contain only allowlisted data; pause/resume under outage.
