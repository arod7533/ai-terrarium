# ADR 007 — Bounded inference and security

Status: Proposed

## Context
Unattended execution must not cause unbounded billing or grant agents access beyond synthetic simulation capabilities.

## Decision
Use external low-cost model API initially (provider TBD). Central gateway enforces per-run and monthly call, token, estimated dollar and runtime budgets; count retries, observer, embeddings and reflections. Reserve estimated maximum cost before request, reconcile actual usage and pause on insufficient funds or unresolved billing uncertainty. Initial monthly target $20 and configurable $2 per five-generation run; no automatic budget increases. Keep secrets in deployment configuration, not prompts or exports. Agents receive no shell, browser, host filesystem, real accounts, live trading or general network tools. Use non-root containers, restricted mounts, scoped tool credentials and outbound destination restrictions where feasible. Treat all model output and notes as untrusted; validate schemas, permissions and display text safely. Separate admin, spectator and publisher capabilities. Emergency stop and backup recovery available locally.

## Alternatives
Unbounded API calls, local GPU inference from day one, direct public write endpoints, model-enforced authorization alone.

## Consequences
Some runs pause before planned duration. Provider billing, token accounting and pricing must be checked; an application estimate is not an absolute provider-side cap. Use provider-side limits where available. No model vendor or actual cost verified yet.

## Validation
Fake provider exceeds caps; no request when reservation fails; retry accounting; secret and cross-agent access tests; public exports contain only allowlisted data; pause/resume under outage.
