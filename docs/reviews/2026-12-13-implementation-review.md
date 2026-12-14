# Independent implementation review

Reviewed commit: `e41a416`. Review date: December 13, 2026 (America/New_York).

## Resolution after review

The subsequent hardening changes address all seven findings below. The original findings remain as the historical review of `e41a416`, not a statement that the corrected code still has those failures. See [checkpoint 6](../checkpoints/006-review-hardening.md) for the implemented safeguards and regression evidence.

The suite now has 86 passing tests. An independent follow-up review of the main fixes found no new blocker in the repaired paths; its protocol suggestion was implemented, followed by an additional nested-evidence allowlist regression. The same local 600-decision fixture traversed 600 full-history records in approximately 0.81 seconds, compared with 180,300 records and 5.56 seconds before hardening. SQL aggregates still examine scalar accounting history, so this is not a claim of constant-time total accounting. No live inference was performed.

## Original review

Scope: all committed Python implementation, tests and project configuration, with architecture/checkpoint documentation checked against the code. One independent agent reviewed without editing; the primary agent separately inspected code, reproduced failures and reconciled findings. Both agents used the same model: this is an independent review pass, not cross-model consensus or an external human audit.

**Verdict: suitable prototype architecture, but the hosted path needs targeted corrections before paid inference.** All 61 existing tests pass. Passing tests establish useful local behaviors but miss the failures below. No live inference, secret access or spending occurred. Production code and tests were not changed during review.

## Findings, in recommended repair order

### 1. P1 — Preserve received evidence before attempting to interpret it

Locations: [OpenRouter response handling](../../src/terrarium/providers/openrouter.py#L176), [ledger dispatch handling](../../src/terrarium/inference.py#L157).

The adapter can raise after receiving an HTTP response but before returning a result to the ledger. The ledger stores only the exception class. A response with a generation ID and valid content but missing cost leaves `response=NULL` and `actual=NULL`. An unexpected routing shape such as `endpoints=null` also raises before persisting an otherwise known cost and receipt. Pausing is appropriate; losing the received evidence makes reconciliation harder and can hide known billing.

Confirmed by both review passes with the real SDK and mocked HTTP. Missing-cost reproduction retained `status=dispatched`, but neither the known receipt nor content. The independent reviewer also reproduced known-cost loss with malformed routing metadata.

Fix: persist allowlisted received evidence and receipt separately from verified/settled billing, before semantic validation. Parse malformed metadata defensively. Unknown billing must retain its reservation; known billing must survive a routing validation failure. Do not turn uncertain requests into automatic retries.

Regression tests: a response missing cost retains its generation ID and output; a response with null/malformed routing retains its receipt and known actual charge; both pause without world effects or another provider invocation.

### 2. P2, pre-live — Catalog mocks do not cover actual optional fields

Locations: [preflight price access](../../src/terrarium/providers/openrouter.py#L94), [catalog fixture](../../tests/test_openrouter.py#L19).

The fixture always supplies `pricing.request`. Preflight indexes it unconditionally. Removing that field produces `KeyError('request')` while all existing tests remain green. A public read-only check of the [Mistral endpoint catalog](https://openrouter.ai/api/v1/models/mistralai/mistral-small-3.2-24b-instruct/endpoints) showed endpoint pricing entries without this field. This confirms the mock is narrower than the external contract; it is not a model inference result.

The same listing includes non-reasoning endpoints that omit `reasoning` support. Requiring that parameter universally also excludes them. Exclusion may be an intentional policy, but should be explicit rather than an accidental assumption that every usable model exposes reasoning controls.

Fix: normalize optional pricing using documented semantics and an explicit policy; reject unknown bounds with an actionable preflight error rather than guessing or raising a raw key error. Express reasoning configuration according to endpoint capability. Preserve strict rejection of unsupported billable dimensions.

Regression tests: a representative recorded catalog fixture, absent optional fees, null/unknown prices, a supported non-reasoning profile and changed endpoint rates. No paid call belongs in these tests.

### 3. P2, pre-live — A malformed tool envelope can still execute

Location: [native-tool normalization](../../src/terrarium/providers/openrouter.py#L217).

The adapter assigns a valid proposal before reading the tool call ID. If the ID is absent, the following lookup raises `KeyError`, which is caught without clearing the proposal. A mocked native `move` with no call ID committed a successful move to Room B and had no recorded `tool_call_id`.

Fix: validate the entire tool envelope (type, ID, name and arguments) before publishing the normalized proposal. A parse failure must not leave a partially accepted action behind.

Regression tests: missing/empty tool ID, wrong tool type and malformed function envelope all incur known billing but produce invalid output with unchanged world state. Assert exact classifications, not a broad set of allowed failures.

### 4. P2 — Run summaries exclude billed requests without world commits

Location: [summary accounting](../../src/terrarium/runner.py#L28).

Summary cost/call totals are computed only from committed world decisions. A billed route mismatch can be stored in the inference ledger while world history stays empty; its summary reports zero cost and model calls. The underlying charge is preserved in this case, but the reported run total is misleading.

Fix: distinguish committed-decision metrics from run-wide attempt/billing metrics. Include known charges, outstanding reservations, ambiguous requests and billed-but-unapplied responses using the ledger. Read-only reporting must not initialize writable schema or invoke a provider.

Regression test: settle a billed response with a routing pause, then inspect a zero-decision run summary; its actual spend must remain visible and its execution status must be paused.

### 5. P2 — Synthetic and hosted accounting share one namespace

Location: [budget identities](../../src/terrarium/inference.py#L66).

Both use `month:{month}` in the same database. Synthetic charges can consume hosted headroom; an ambiguous fake request can block a hosted run; different immutable fake/hosted monthly caps can prevent configuration. Current tests isolate these modes in separate temporary databases, so they never exercise the collision.

Fix: separate accounting namespaces by synthetic/hosted mode, or explicitly enforce separate databases. Preserve real shared limits across all hosted roles/runs. Reporting must keep synthetic and billed money distinguishable.

Regression tests: fake and mocked-hosted runs coexist without affecting each other's balances or pauses; two hosted runs still share the intended monthly cap.

### 6. P2 before scaling — Full-history reads make normal advancement quadratic

Locations: [per-decision replay](../../src/terrarium/provider_loop.py#L23), [admission scans](../../src/terrarium/inference.py#L93), [status scans](../../src/terrarium/inference.py#L180).

Every decision replays all preceding history. Admission separately fetches full attempt rows, including request/response JSON, and inspects them for monthly/run balances. Historical payloads get loaded repeatedly while holding the write transaction.

A temporary 600-decision all-wait fixture traversed 180,300 world-history records and completed in approximately 5.56 seconds on the development machine. This is one synthetic local measurement, not a deployment benchmark. The 18-decision demo is small enough that this is not a present performance emergency, but monthly accumulation makes the access pattern needlessly expensive.

Fix: verify full history at startup or explicit audit; advance from materialized state/cursor and the last outcome. Store/query accounting and pause status in columns, aggregate in SQL, and add indexes based on query plans. Avoid caching an unaudited second balance authority or adding a workflow service to solve a local query problem.

Regression evidence: verify query/work growth across run sizes, ensure recovery/hash checks remain intact, and test multiple runs sharing a budget. Prefer bounded-work assertions over flaky wall-clock thresholds.

### 7. P2 robustness — World commit trusts caller-supplied effects

Location: [authoritative commit](../../src/terrarium/persistence.py#L97).

Commit checks the settled proposal, cost, identity and prior state, but does not verify that `state_after` and `result` follow from that action. The independent reviewer settled a valid wait, supplied a fabricated moved outcome and nonexistent location, and committed it successfully; replay accepted the internally consistent stored state.

No current model-facing path supplies these fields directly: the shared loop derives them from the reducer. This is an internal boundary weakness, not a demonstrated external exploit.

Fix: derive the effect at the authoritative commit boundary or verify the caller's effect against the reducer and typed state before insertion. Keep the transaction free of external calls.

Regression tests: tampered state, outcome and context cannot bypass the world rules, while repeated identical legitimate commits remain idempotent.

## Assessment of test quality

The suite is not merely testing mock call counts. It uses actual SQLite transactions, child processes that exit without cleanup, state-preservation checks, persisted feedback, cached response recovery and the actual provider SDK through mocked HTTP. Those are meaningful choices worth keeping.

The main weakness is fixture narrowness and incomplete negative assertions:

- The missing-cost test verifies pause/no resend but never requires preservation of the received receipt. Its exception path therefore passes while losing important evidence.
- The invalid-output test accepts either `invalid_output` or `rejected` for every case. It should separately assert schema failure versus domain failure.
- The catalog fixture encodes assumptions about mandatory pricing fields and universal reasoning support.
- There are no mixed synthetic/hosted budget tests, billed-pause summary tests, malformed tool-ID tests or inconsistent commit-effect tests.
- Recovery comparisons reuse the production resolver for their baseline. This is useful for recovery equivalence, but independent world-rule assertions are still necessary to catch a reducer bug shared by both paths. Existing world tests provide a start.

## Architecture verdict

Keep the pure world reducer, explicit provider protocol, separate inference/domain lifecycles and one SQLite writer. Avoid introducing a framework, queue, vector service or tracing server to address these findings. The needed changes are stronger boundaries, evidence retention, representative contract fixtures and more efficient queries.

The safe next piece is a focused hardening pass: preserve response evidence, repair tool parsing, normalize external contracts, isolate synthetic accounting and correct reporting. Then re-run an independent review and only afterward proceed to paid operational qualification. Complete operator resolution, deployment/backup recovery and exact endpoint verification remain known unfinished release gates, not newly discovered claims of implemented functionality.
