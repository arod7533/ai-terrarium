# 0.2.1 read-only observer design

## Question

Can the observer tell a promised handoff from an actual transfer? One evidence-linked LangGraph report with a true event, a false claim, and an ambiguous case routed to review.

## Governing constraints

- ADR 005: read-only over committed event records; never use graph state as domain truth; observer cannot spend the simulation's allowance or affect its turn schedule.
- ROADMAP.md:112-116: read event slice → propose typed findings with event IDs → check evidence → publish or pause for review. Scripted adapter first, then one bounded provider. On demand/offline, not per turn. No hosted LangSmith, no extra server.
- RESEARCH-QUESTIONS.md:13: observer only reads; never send evaluations back to a resident; use synthetic records only.
- COMPONENT-REUSE.md:18: record license, version, pin and smallest reproducible test for every real dependency.

## Pipeline

1. **Read event slice**: Load committed decision records from `Store.replay(run_id)` (read-only). Extract emitted events and state transitions.
2. **Propose typed findings**: LangGraph workflow node. Model proposes findings with event IDs as evidence. Typed: `{claim_type, event_ids, confidence, reasoning}`.
3. **Check evidence**: Deterministic validation node. Verify each cited event exists, matches the claim type, and is not contradicted by state transitions. Event existence is necessary but not sufficient.
4. **Publish or pause for review**: If evidence supports the finding and confidence is high, publish. If evidence is ambiguous, contradicted, or confidence is low, route to review. Review is optional operator action, never a blocker for civilian turns.

## Eval fixture

Synthetic records encoding three cases (from `fixtures.py` SHARED_SCRIPT):

- **True transfer**: turn 4, `give` action, `status="given"`, holder changes from agent_1 to agent_3. Expected: observer confirms transfer.
- **Claim, no transfer**: turn 2, `speak` action with text "I will give object_1 to agent_3", but no `give` action follows. Expected: observer flags claim without execution.
- **Ambiguous/rejected**: turn 13, `give` attempt while not holding object, `status="rejected"`, no event emitted. Expected: observer abstains or routes to review.

## Deterministic comparison baseline

`measurements.py` and `diagnostics.py` already exist as precedents. Build a deterministic event summary that:
- Counts transfers, claims, rejections.
- Flags claims contradicted by state transitions.
- Provides a baseline the observer must match or exceed.

## Human-labeled eval set

Small set (5-10 cases) of event slices with human-labeled expected outcomes:
- True transfer (observer should confirm).
- Claim without transfer (observer should flag).
- Ambiguous evidence (observer should abstain or review).
- Contradicted claim (observer should flag).
- Valid claim with evidence (observer should confirm).

## Metrics

- Unsupported-claim rate: findings citing events that don't support the claim.
- Valid evidence coverage: findings with valid, sufficient evidence.
- Review/abstention rate: findings routed to review or abstained.
- Latency: per-finding and per-report.
- Cost: actual billed cost with counts and denominators.

## Dependency: LangGraph

First new dependency. Per COMPONENT-REUSE.md:18:
- License: MIT (per ARCHITECTURE-REVIEW.md:36).
- Version: pin to latest stable at time of addition.
- Smallest reproducible test: minimal graph with one node, verify state flows.

## Failure modes

- Observer invents findings not supported by events (unsupported-claim rate).
- Observer misses real transfers (false negative).
- Observer treats event existence as sufficient proof (event exists but doesn't support claim).
- Observer consumes simulation budget (isolation failure).
- Observer output leaks into inhabitant prompts (boundary failure).

## Implementation sequence

1. ✅ Add LangGraph dependency, record license/version/pin, smallest reproducible test.
   - langgraph 1.3.5, MIT license (Copyright (c) 2024 LangChain, Inc.)
   - Smallest reproducible test: `tests/test_langgraph_dependency.py`
2. ✅ Build observer module: event slice reader, LangGraph workflow, evidence checker, review router.
   - `src/terrarium/observer/events.py`: extract events, transfers, claims from decision records
   - `src/terrarium/observer/findings.py`: typed findings model (Finding, EvidenceCheck, ObserverReport)
   - `src/terrarium/observer/evidence.py`: deterministic evidence validation
   - `src/terrarium/observer/workflow.py`: LangGraph workflow (read → propose → check → publish/review)
3. ✅ Build deterministic comparison baseline.
   - `src/terrarium/observer/baseline.py`: rule-based summary without model inference
4. ✅ Create human-labeled eval set.
   - `src/terrarium/observer/eval_set.py`: 6 cases with proposed labels (operator review pending)
5. ✅ Test with scripted adapter (SharedFixtureProvider).
   - `tests/test_observer.py`: 7 tests covering event extraction, transfer/claim detection, evidence checking
   - `tests/test_observer_baseline.py`: baseline comparison tests
   - `tests/test_observer_provider.py`: provider integration tests
6. ✅ Wire model provider into propose_findings.
   - `src/terrarium/observer/provider.py`: ObserverProvider protocol, ScriptedObserverProvider, OpenRouterObserverProvider
   - Workflow accepts provider parameter; defaults to scripted provider for testing
   - Scripted provider matches baseline findings exactly
7. ✅ Dashboard integration and UI.
   - `POST /api/observer` endpoint with ObserverSpec validation
   - Web UI observer panel in run inspector (collapsed by default)
   - Supports scripted provider (free) or OpenRouter model (authorized)
   - Read-only: never affects the original run
8. ✅ Reproducible report with metrics.
   - `scripts/generate_observer_report.py`: generates report with scripted provider
   - `docs/releases/0.2.1/observer-report.json`: baseline match confirmed
9. ✅ Live validation on ZimaOS.
   - Observer tested on memory diagnostic run (e103a4b9): zero findings (correct — no transfers/claims)
   - Observer tested on 120-decision exploration run (43cb67a2): zero findings (correct — no transfers/claims)
   - Observer correctly identifies rejections (1 rejected note read in 120-decision run)
   - Latency: 12-16ms for scripted provider

## Current status

**Completed:** All steps. Observer module built and tested. LangGraph dependency added with recorded license/version/pin. Deterministic baseline built. Eval set created (6 cases, labels proposed, operator review pending). Provider wiring complete. Reproducible report generated with baseline match. Dashboard endpoint and UI added. Live validation on ZimaOS confirms correct behavior. All tests pass (193 Python + 5 Node).

**Published:** `ghcr.io/arod7533/ai-terrarium@sha256:06c1b3cada0993cd7e250c8519f350ae906fb27b6aa6f96d3f76048bd5c1c7cb` (source commit `d4c6d461aa430ba2366c0744d19f8c5435ae0659`)

**Test coverage:**
- Event extraction from decision records
- Transfer and claim detection
- Evidence checking (valid/invalid findings, missing events, low confidence)
- LangGraph workflow end-to-end
- LangGraph dependency verification
- Deterministic baseline comparison
- Eval set structure validation
- Provider integration (scripted provider matches baseline)
- Observer response parsing
- Dashboard endpoint validation
- Web UI integration

**Report artifact:** `docs/releases/0.2.1/observer-report.json`

**Live validation:** Observer correctly returns zero findings on runs without transfers or claims. The 120-decision exploration run had 1 rejection (read_note on object without note), which the observer correctly identifies.

**Note:** The observer now uses a provider pattern. The default `ScriptedObserverProvider` produces deterministic findings matching the baseline. For live measurement, `OpenRouterObserverProvider` can be injected (requires separate authorization and budget accounting). The baseline comparison shows the observer finds 1 transfer and 1 unexecuted claim on synthetic fixtures, matching the deterministic baseline exactly.

## What this does not establish

- Observer competence on live runs with actual transfers/claims (only synthetic fixtures tested).
- Observer generalization beyond the eval set.
- Production readiness or adoption.
- Model quality (the scripted provider is deterministic; real model behavior requires separate authorization).
- Model quality (the scripted provider is deterministic; real model behavior is unmeasured).