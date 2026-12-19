# Checkpoint 7: canonical and provider-native model identities

The first bounded paid smoke on the private ZimaOS app returned a billed response and then paused before committing a world decision. Operator-supplied diagnostics showed:

| Evidence | Observed value |
|---|---|
| Requested/root model | `mistralai/mistral-small-3.2-24b-instruct` |
| Selected provider | `DeepInfra` |
| Selected routing model | `mistralai/mistral-small-3.2-24b-instruct-2506` |
| Routing | Direct, attempt 1, no BYOK, empty pipeline |
| Recorded charge | 9 microdollars ($0.000009), rounded upward to ledger precision |

This is evidence of a received live response and recorded charge, not a successful three-decision smoke or a demonstrated social result. The operator checked the local ledger without exposing a key or sending another model request. The fixture records only the shared routing/cost fields; model content and a generation ID were not supplied and are synthetic in the regression tests.

## Cause and correction

The original adapter compared the selected model's native name literally to the OpenRouter canonical name. The current [endpoint catalog](https://openrouter.ai/api/v1/models/mistralai/mistral-small-3.2-24b-instruct/endpoints) names the reviewed DeepInfra FP8 route with the dated native serving ID. These identifiers occupy different naming layers.

`providers/identities.py` contains a narrow reviewed mapping for the exact canonical model, provider and endpoint. Preflight requires the catalog descriptor to match that reviewed mapping and freezes accepted routing IDs plus their provenance in the v3 manifest. There is no suffix stripping, prefix match or acceptance of names learned from a completion itself. Unknown routes retain exact canonical matching; changed native revisions require another review.

The response must still have the exact requested/root canonical model, correct provider, a direct first attempt, no BYOK, one selected route and no transformation pipeline. Recognizing the native name does not prove exact serving hardware, unchanged weights or provider internals.

## Recovering already billed work

New parser code must not silently clear an old stored pause. The authenticated operator action **Recheck saved routing**:

1. Acquires the same single-worker lock and requires saved evidence, known settled cost and a routing-only pause.
2. Requalifies the catalog without sending inference; model/route/rates/limits must match the original run.
3. Normalizes the saved response under the corrected policy.
4. Rejects changes to charge, receipt, usage or proposal.
5. Atomically records the old/new policy and response in the audit log, updates only the identity policy/validation metadata and clears the routing pause.

Raw evidence, request, actual/reserved amounts and world cursor are unchanged. The UI run stays paused until **Resume** is explicitly requested. Resume can reuse the stored first response, then dispatch only the remaining authorized decisions. It cannot move the run into a new accounting month. Missing/ambiguous billing, a different provider/revision, transformations, overruns or changed prices still stop recovery.

This is a narrow upgrade for settled routing-only pauses. Old v2 hosted runs paused for other reasons do not gain a general upgrade/resume path here; they require a separately reviewed explicit profile upgrade. Fake run profiles are unchanged. Do not advertise universal compatibility with all saved hosted profiles.

## Test evidence

Offline tests combine the operator's exact routing fields with clearly synthetic output/usage. They prove accepted reviewed identity, rejection of other revisions/providers/fallbacks, refusal of silent profile upgrade, immutable billing/proposal, durable audit history, protected UI diagnostics and recheck with an HTTP transport that fails any POST. Existing persistence, crash recovery and spending tests still apply. No additional live inference is used to test this fix.

Interview explanation: “A gateway's canonical model ID and a backend's native serving name can differ. We pin a reviewed mapping rather than trusting a response to define its own identity. Recovery revalidates existing evidence without rebilling, while keeping policy changes explicit and preserving the original receipt and charge.”

## Completed live structured-output smoke

After installing commit `106730f` (image digest `sha256:62ccdb7f37eb2d0f5d29c46ac480304042ea6648ba81554b52df8d7b7c965218`), the operator rechecked the saved response in the UI and explicitly resumed the same run. The operator's final Run inspector screenshot showed:

| Metric | Observed result |
|---|---|
| Run prefix | `028e87c1` |
| Mode | Live OpenRouter, structured JSON, Mistral Small 3.2 through DeepInfra FP8 |
| Original allowance | $0.10 |
| Status | Completed |
| Committed decisions | 3 |
| Outcomes | 3 moved: Room B → Room A → Room B, from initial Room A |
| Attempts / dispatch markers | 3 / 3 |
| Ledger cost | 29 microdollars ($0.000029), including the original 9-microdollar response |
| Unresolved attempts / reserved funds | 0 / 0 |
| Accounting paused | False |

The post-recheck screenshot showed one recorded dispatch and the same 9-microdollar charge before resume. The final screenshot showed three dispatches for three decisions, consistent with reusing the saved first response and sending two additional requests. This is operator-reported UI evidence, not an independently downloaded database or provider-invoice audit. Costs are conservatively rounded to integer microdollars; exact token usage and per-decision latency were not supplied in these screenshots.

The run establishes a bounded end-to-end structured-output path, applied legal moves, preserved billing across the pause and successful recovery of the saved response. It does not establish long-run reliability, cooperation, useful memory, native-tool compatibility on the live route, exact serving weights/endpoint identity or completion of every 0.1 gate. Waiting and invalid actions are covered by scripted tests, not by this all-move live sample. Live-history replay/restart inspection and a separately bounded native-tool contract smoke remain follow-up evidence to collect.
