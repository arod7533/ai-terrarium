# Checkpoint 6: green tests can still miss broken boundaries

The [independent review](../reviews/2026-12-13-implementation-review.md) found failures despite 61 passing tests. The hardening work addresses each finding with behavioral regressions, rather than making the same fixtures more permissive.

| Decision | Safeguard and evidence |
|---|---|
| Save evidence before interpretation | The hosted adapter returns allowlisted received evidence using the actual SDK's raw-response interface. The ledger commits it before normalization. Missing billing and malformed routing retain receipts/output; known charges survive validation failures. |
| Recover locally after receiving a response | Child processes exit after evidence persistence. Restart normalizes that saved evidence and commits the world action without another HTTP POST. Unknown billing still pauses with its reservation held. |
| Validate complete tool envelopes | Missing/empty call IDs, wrong types and absent function envelopes produce `invalid_output`, retain known cost and preserve world state. No partially assigned proposal escapes parsing. |
| Use representative external contracts | A source-attributed public catalog snapshot omits request fees and reasoning support. Preflight accepts the explicit omitted-fee policy, omits unsupported reasoning controls, and requires structured-output capability for strict-schema mode. Null/unknown rates still fail with `PreflightError`. |
| Separate synthetic from hosted accounting | Different budget namespaces isolate fake charges, holds and pauses. Multiple hosted runs still share the hosted monthly cap. Atomic migration preserves original charges/holds and does not rewrite recorded responses. |
| Report all known run charges | Read-only summaries include billed-but-unapplied attempts, unresolved requests, held funds and accounting pauses. Committed-world cost is separately identified. |
| Verify effects at authoritative commit | The reducer rechecks proposed effects/outcomes/context under the world transaction. Fabricated records are rejected; legitimate repeat commits stay idempotent. |
| Remove unnecessary historical payload reads | Scheduling uses current-state snapshots after startup verification. Indexed SQL sums scalar accounting fields without deserializing prior request/response bodies. |

## Measurement

The same temporary 600-decision all-wait fixture traversed 180,300 full world-history records before hardening, versus 600 afterward (empty startup replay plus the final history). One local run took approximately 5.56 seconds before and 0.81 seconds after. These are development-machine observations, not stable latency guarantees or NAS results. Regression tests assert bounded full-replay calls instead of flaky timing thresholds.

SQL balance aggregates still grow with relevant scalar attempt history. The improvement does not make all accounting constant-time, and does not justify claiming linear total work for an arbitrarily long run. If this becomes a measured bottleneck, consider transactionally maintained, auditable balances; do not install a queue or workflow server to avoid straightforward query work.

## How to inspect

Run `uv run pytest -v`. Tests cover receipt retention, malformed data, exact schema/domain outcome classifications, process death after receipt capture, read-only paused-run reporting, mixed accounting modes, legacy schema migration, invalid commit effects and query shape/index use. Contract fixtures are offline; no test needs a real key or paid call.

The HTTP error path also retains an available `x-generation-id` header and known charge. Received evidence excludes authorization headers, arbitrary transport error messages and hidden model reasoning. A network timeout with no response remains uncertain and is not resent.

The provider protocol distinguishes providers that return parsed results from providers that return received evidence and implement `normalize_response`. Fixture adapters and the hosted adapter continue through the same shared world loop.

## Limits and interview explanation

No paid smoke or production deployment is claimed. Full operational token/time/role limits, operator resolution, backup/restore evidence and exact endpoint verification remain separate gates. Earlier `openrouter-v1` profiles must be explicitly requalified as a new run under the revised adapter contract; an incompatible profile is not silently resumed. Existing synthetic run configuration stays compatible.

“An independent review challenged our assumptions rather than treating a green suite as proof. We found a malformed tool envelope could execute and a billing-validation failure could discard the receipt needed to reconcile it. We added durable evidence capture before interpretation, negative tests with exact expected outcomes, and a recorded external contract fixture. We measured and removed repeated world-history reads while acknowledging the remaining scalar aggregation cost.”
