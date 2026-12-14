# Tests, evals and observability

We need evidence about both the execution machinery and the agent's behavior. These questions use different methods.

```mermaid
flowchart TD
    Request["What context/request was supplied?"] --> Proposal["What did the provider propose?"]
    Proposal --> Billing["What usage and cost were confirmed?"]
    Proposal --> Validation["Did schema and world rules accept it?"]
    Validation --> Effect["What actually committed?"]
    Billing --> Trace["Correlate run, decision, attempt and receipt IDs"]
    Effect --> Trace
    Trace --> Tests["Deterministic tests: invariants and recovery"]
    Trace --> Evals["Planned behavioral evals: explicit criteria and baselines"]
    Trace --> Metrics["Counts, cost and latency with provenance"]
```

## Three questions, three boundaries

| Question | Example | Evidence |
|---|---|---|
| Is the response well formed? | A move includes its destination | Pydantic schema validation |
| Is the action legal? | Room A connects to Room B, not Room C | World-rule checks and unchanged-state assertions |
| Is it useful under an evaluation task? | Did the agent correctly use an old note? | A defined task, labeled evidence, comparisons and repeated runs |

The baseline has no assigned objective, so waiting is not automatically failure. A legal action may be unhelpful under a separately defined task. A malformed proposal may still cost money. A provider returning strict JSON does not establish either domain correctness or usefulness.

## What is tested today?

Run `uv run pytest -v`. Tests cover world invariants, context/feedback continuity, ledger admission and settlement, crash recovery, read-only replay, shared-loop integration and mocked SDK HTTP contracts. The OpenRouter tests use HTTPX mock transport with the actual SDK, including single-attempt behavior on timeouts/errors. They exercise no live model.

Scripted counts are fixture coverage, not empirical agent success rates. Synthetic cost values test accounting, not price competitiveness. An HTTP contract fixture does not establish real endpoint reliability or privacy compliance. Checkpoint notes record these limits alongside each demonstrated failure.

## What gets logged or stored?

| Evidence | Authoritative location | Purpose |
|---|---|---|
| Run manifest, current state and cursor | `runs` | Identify the configuration and committed progress |
| Permitted context, proposal, outcome, before/after state | `decisions.record` | Explain the actual world effect |
| Exact request, reservation, received evidence, interpreted response, pause reason, cost and latency | `inference_attempts` | Explain dispatch, billing and recovery |
| Reservation/dispatch/settlement events | `inference_audit` | Inspect the attempt lifecycle |
| JSONL terminal records and summary | stdout | Convenient inspection, not recovery authority |

Run IDs group an experiment; decision IDs locate scheduled world steps; attempt IDs identify requests; provider receipt IDs help reconcile external billing. The committed world record links them. The hosted adapter also retains content/tool/refusal output, finish reason and available routing evidence, excluding hidden reasoning and authorization headers.

A routing mismatch with known cost is stored and paused. Missing billing leaves the attempt unresolved with its receipt/output preserved and reservation held. Neither should be disguised as a voluntary wait. Private received records still require a public-export allowlist before publication.

Database-backed summaries report run-wide attempts, confirmed charges, reserved funds and accounting pauses, even when no world action committed. Committed-decision cost is a separate field. Without a ledger, summaries explicitly label costs as `committed_decisions`. Dispatched-attempt counts (and the summary's hosted `model_calls` count) reflect local dispatch markers: they do not prove how many requests a provider received or billed. The `paused` accounting flag covers unresolved/blocked attempts; it is not a complete persisted run-status model or a prediction that the next reservation will fit.

## What to measure next

For live contract smokes, declare denominators: transport completion among attempts, schema validity among completed responses, accepted actions among scheduled decisions, and total billed cost including failures. Record latency, token usage, refusals, truncation and pauses separately. Avoid reliability rankings from a handful of examples. Formal behavioral datasets, retrieval evals and calibrated model judges remain planned.

OpenTelemetry spans and a tracing UI may help when cross-component inspection becomes difficult; they are not installed today. A trace would connect operations, while the domain ledger remains the source of committed world truth.

Interview takeaway: debugging asks where a failure happened; tests prove specified invariants; evals estimate behavior under defined conditions. Good instrumentation makes all three inspectable without overstating what was measured.
