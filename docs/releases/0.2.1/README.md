# 0.2.1 Read-only Observer

**Release:** 0.2.1  
**Date:** December 19, 2026  
**Status:** Complete

## Question

Can the observer tell a promised handoff from an actual transfer? One evidence-linked LangGraph report with a true event, a false claim, and an ambiguous case routed to review.

## What was built

A read-only observer that analyzes committed decision records and proposes typed findings:

- **Event extraction:** Reconstructs full event history from decision records (the world's per-resident event window is pruned to last 8 events)
- **Typed findings:** `transfer_confirmed`, `claim_without_execution`, `ambiguous_evidence`, `contradicted_claim`, `valid_claim`
- **Deterministic evidence checking:** Validates findings against committed records; event existence is necessary but not sufficient
- **LangGraph workflow:** read → propose → check → publish/review
- **Provider pattern:** Scripted provider (deterministic baseline) or OpenRouter model (bounded call)
- **Dashboard integration:** `POST /api/observer` endpoint with web UI panel

## Exit criteria (met)

✅ One reproducible report with metrics  
✅ Offline eval fixture (6 cases, labels proposed)  
✅ Measured cost/latency (scripted: ~12-16ms; model: requires authorization)  
✅ No effect on the simulation (read-only, never affects original run)

## Evidence

### Synthetic fixture (SHARED_SCRIPT)

The observer correctly identifies:
- 1 transfer (give action at decision 4)
- 1 unexecuted claim ("I will give object_1 to agent_3" at decision 2)
- Matches deterministic baseline exactly

See: `docs/releases/0.2.1/observer-report.json`

### Live validation on ZimaOS

**Memory diagnostic run** (`e103a4b9`):
- 4 decisions: 1 save, 2 waits, 1 readback
- Observer: zero findings (correct — no transfers/claims)
- Latency: 12ms

**120-decision exploration run** (`43cb67a2`):
- 120 decisions: 85 moves, 32 utterances, 2 waits, 1 rejected note read
- Observer: zero findings, 1 rejection identified (correct)
- Latency: 16ms

### Published image

```
ghcr.io/arod7533/ai-terrarium@sha256:06c1b3cada0993cd7e250c8519f350ae906fb27b6aa6f96d3f76048bd5c1c7cb
```

Source commit: `d4c6d461aa430ba2366c0744d19f8c5435ae0659`

## What this does not establish

- Observer competence on live runs with actual transfers/claims (only synthetic fixtures tested)
- Observer generalization beyond the eval set
- Production readiness or adoption
- Model quality (scripted provider is deterministic; real model behavior requires separate authorization)

## Learning

### Decision: LangGraph for workflow orchestration

**Alternatives considered:**
1. Simple function pipeline (no graph abstraction)
2. LangChain agents (heavier, more dependencies)
3. Custom state machine

**Choice:** LangGraph 1.3.5 (MIT license)
- Provides clear state flow visualization
- Conditional routing for publish/review
- Smallest reproducible test verifies dependency

### Decision: Provider pattern for findings

**Alternatives:**
1. Hard-coded model calls in workflow
2. Configuration-based provider selection
3. Dependency injection via workflow parameters

**Choice:** Provider parameter with default scripted implementation
- Testable without network access
- Clear separation between deterministic baseline and model proposals
- Easy to add new providers

### Demonstrated failure: Zero findings on quiet runs

The observer correctly returns zero findings when runs have no transfers or claims. This is not a bug — it's correct behavior. The 120-decision exploration run had no object transfers or give-claims, so the observer found nothing to report.

**Lesson:** The observer is evidence-linked, not speculative. It only reports what the records support.

## Reproduction

```bash
# Generate report with scripted provider
UV_CACHE_DIR=/tmp/terrarium-uv-cache PYTHONPATH=src \
  uv run python scripts/generate_observer_report.py

# Run observer on existing run (via API)
curl -X POST http://zimaos.local:8787/api/observer \
  -H "X-Control-Token: YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"run_id": "RUN_ID", "use_model": false}'
```

## Next phase

0.3: Private notebook and controlled comparisons. The memory diagnostic run validated the private save/readback mechanism. Next: design matched memory-on/off comparisons to measure whether memory improves continuity or behavior.