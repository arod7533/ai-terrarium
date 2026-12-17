# Terrarium 0.1: bounded single-agent foundation

Closed December 16, 2026 (America/New_York). Runtime candidate: commit `797c50c`; published ZimaOS image `ghcr.io/arod7533/ai-terrarium@sha256:a63b17e7258dc124f7d061da365bd2bfa1ec0770a33001e56a46ae892f131499`.

The engineering claim is that a model proposal cannot bypass deterministic world rules, and recorded decisions can be inspected without more inference. The thing to watch is a legal move, a deliberate wait and an impossible move that leaves the world unchanged. [scripted.jsonl](scripted.jsonl) is the complete synthetic 18-decision artifact, not live model output.

## Acceptance evidence

| Gate | Evidence |
|---|---|
| One agent, two rooms, typed actions and deterministic rules | Shared resolver and world tests; no goals, roles or rewards |
| 18-decision scripted demonstration | Saved replay: 6 moves, 6 waits, 3 rejected moves, 3 invalid outputs; every wait/failure preserves state |
| Restart and zero-inference replay | Closeout executed four decisions, restarted via a separate CLI process, completed 18, compared resume/replay output exactly and repeated completed resume without change |
| Atomic effects and conservative dispatch recovery | Process-death tests around world commits, dispatch and response settlement; uncertain requests are not automatically resent |
| Cost controls | Admission/settlement, shared monthly cap, held reservations, overruns and billed invalid-output tests; synthetic and hosted pools separated |
| Bounded structured live smoke | Run `028e87c1`: 3 moved / 3 decisions, 3 dispatch markers, 29 microdollars; no unresolved attempts or reserves |
| Bounded required native-tool live smoke | Run `7fd00e56-f2e3-44c5-949e-622562511479`: 3 moved / 3 decisions, 3 settled/dispatched attempts, 54 microdollars; no unresolved attempts or reserves |
| Target deployment and persistence | Operator verified ZimaOS secret/storage readiness, offline history across restart and completed live history/details after app restart |
| Verification | 123 offline tests pass; JavaScript syntax check passes; runtime candidate passed GitHub Linux container build, readiness and HTTP startup checks; independent review found no production blocker |

Live results above are operator-supplied UI/record evidence. The native first decision includes a genuine move call, 200 input/11 output tokens and about 1,010 ms latency. Complete per-decision latency/token data and an independent invoice/database audit are unavailable. Dispatch counts describe persisted markers, not proof of external exactly-once execution.

## Reproduce without credentials

From the repository root, use a fresh database path:

```sh
uv sync --locked
uv run pytest -q
PYTHONPATH=src uv run python -m terrarium run --db /tmp/terrarium-01.sqlite --run-id release-0.1-scripted --steps 4
PYTHONPATH=src uv run python -m terrarium resume --db /tmp/terrarium-01.sqlite --run-id release-0.1-scripted
PYTHONPATH=src uv run python -m terrarium replay --db /tmp/terrarium-01.sqlite --run-id release-0.1-scripted
```

A reused database/run ID deliberately fails creation instead of overwriting history. Replay opens the database read-only and calls neither the model nor the reducer. No paid rerun is needed to reproduce the deterministic artifact.

## Failures that informed the design

The first structured response paused because the gateway canonical model ID differed from the provider-native serving ID. A narrowly reviewed mapping and audited saved-response revalidation recovered it without rebilling; [checkpoint 7](../../checkpoints/007-live-routing-identities.md) records the evidence.

The first native run had 3 moves and 3 invalid outputs over 6 decisions, costing 124 microdollars. One inspected failure returned fenced JSON instead of a tool call. The required-tool request and explicit instructions now match the parser contract, under a new native profile version; [checkpoint 8](../../checkpoints/008-native-tool-contract.md) preserves both failed and successful observations. These samples are different request treatments, not a controlled model comparison.

## Boundaries and next work

0.1 meets the minimum release criterion: 18 scripted decisions plus bounded live smokes, validated outputs, replay, restart and cost tests. The roadmap's larger 18-turn live benchmark remains a prerequisite for longer comparisons, not evidence already collected here. The private dashboard/deployment was brought forward by operator request; the simulation remains one agent and two rooms.

This release does not establish long-run model reliability, useful memory, RAG, multi-agent coordination, social emergence, unattended operational readiness, NAS power-loss recovery or guaranteed provider invoice limits. Local budget admission, prepaid balance and provider key limits remain separate controls. The known Starlette TestClient/httpx deprecation warning is nonblocking.

Before expanding 0.2, define its observable question and a small evaluation baseline. Keep deterministic state/recovery tests separate from probabilistic model evaluations. No extra rooms, framework, vector store or paid benchmark is required to close 0.1.

Interview explanation: “I separated model proposals from authorized state changes, persisted effects atomically, and treated external inference as a separately billed operation with uncertain failure states. Tests prove the engine invariants; short live smokes prove compatibility. Neither alone demonstrates model reliability.”
