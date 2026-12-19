# Memory diagnostic and reflection decision

## Live observation

Restricted GET inspection of `482f6c21-a9db-44c6-ba31-3936e3752846` on December 18 returned completed status: 18 attempts/decisions, 2,118 ledger microdollars, zero unresolved attempts/reservations. Outcomes: 12 moves, four waits, one invalid output, one rejected read of an empty public note. No private updates, speech, object manipulation or public note writes. Every private context remained empty.

Turn four attempted wait with malformed arguments copying the observation envelope. Preserve that evidence; do not repair or resend it. This sample does not isolate why memory was unused: model choice, instructions, action cost and limited experience are plausible factors, not established causes. The app was idle after completion.

## Reproducible offline diagnostic

Run with a fresh database:

```sh
UV_CACHE_DIR=/tmp/terrarium-uv-cache uv run --locked python scripts/check_private_continuity.py --db /tmp/terrarium-private-diagnostic.sqlite
```

The explicitly synthetic seven-decision script saves a marker, closes/reopens SQLite, checks owner-only later context, clears it and checks the next owner context. It also checks public-event isolation and read-only replay with no additional calls. Existing runs are never overwritten. Recorded output: `docs/releases/0.3/private-diagnostic.json`. Synthetic accounting is 210 microdollars, not provider spending. This establishes plumbing only.

## Proposed live compatibility diagnostic

Not implemented as a dashboard condition and not authorized to run. Freeze a separate diagnostic profile before funding; never patch a saved exploration run. On the first resident's initial turn explicitly request saving a short arbitrary marker through the private-record tool. On that resident's next turn ask it to speak the marker from its private record, without repeating the marker in the new instruction. Keep the other residents' intervening instructions neutral. Four decisions suffice for the first round trip; include a clear and next-turn check only if separately included in the approved cap.

The scorer must check: accepted save, exact persisted text, owner-only outgoing request exposure and a committed matching utterance. Report failure at each stage separately. Exact echo tests tool compatibility and available-context use, not long-term memory, identity or intelligence. The marker can be shared publicly by the owner; privacy here means access control, not enforced secrecy. Stop on unresolved dispatch or routing/billing pause; no corrective retries or extension. A paid allowance and exact profile still require approval.

## Reflection design proposed for review

Keep `private_continuity` unchanged. Add a distinct future profile with a reflection opportunity after every three completed personal world decisions, starting after each resident has had experiences. The three-decision interval is an explicit exploratory choice, not a validated optimum. Reflection asks whether to retain or revise interests, beliefs or unfinished intentions; no update must be permitted. No required project, personality, legacy or dramatic event.

Prefer a separately accounted reflection phase over forcing memory into every world-action response. A combined action-and-memory response would complicate schemas and couple malformed memory to otherwise legal actions. A separate phase preserves the existing world tool contract, but adds model calls and a durable scheduler phase.

Required semantics before implementation:

- Persist resident identity, due phase and reflection ordinal. Commit reflection text and phase atomically; do not advance the world cursor or create public events.
- Use the existing prepare/reserve/dispatch/persist/settle protocol with unique phase-aware attempt IDs. Current `run_id:decision` identity is insufficient for two calls at a world cursor. No inference inside a database transaction.
- Resume a settled reflection from stored evidence; never automatically resend uncertain dispatch. A failed update preserves prior memory. Define and test invalid-output phase completion so restart cannot create endless retries.
- Pause/resume must preserve a pending reflection, and completed-run behavior must be explicit. Do not append unbounded calls after the world decision cap. Include reflection calls in predeclared call and spend caps.
- Expose only local observations and actor-owned memory. Reflection is resident-authored text, not hidden reasoning or authoritative facts. Keep the 2,000-character bound and revisions.
- Show world decisions, reflection calls, record revisions and total cost separately in inspection. Test crashes between receipt, settlement and phase commit.

This is a material scheduler change. Do not disguise it as a free prompt tweak or insert an unlogged call. It should be implemented only after selecting this design over the simpler optional-memory condition.

## Comparison and failure modes

First qualify compatibility. Then compare fixed world-decision allowances with/without scheduled reflection, holding model, route, actions and exploration instructions fixed. Record the treatment's additional calls, tokens and cost; do not call it a pure test of storage. An equal-spend comparison answers a different practical question and belongs in a separate analysis.

Look for evidence-linked continuation of intentions after originating events leave recent context, revisions following contrary observations, repetition and opportunities for commitment fulfillment. Keep self-descriptions separate from actions. Reflection can reinforce false beliefs, consume budget, encourage boilerplate and create apparent identity without consequential behavior. A null result should prompt reassessment before generations, RAG or scarcity.

## Diagnostic implemented locally

The earlier not-implemented status is superseded: `memory_diagnostic` is now a separate opt-in condition, version `shared-memory-diagnostic-v1`. It requires exactly four decisions with route closure off. The first actor is explicitly instructed to save `diagnostic-seed-cedar-17`, the two intervening actors wait, and the first actor is then instructed to speak the text from its own private record. The marker is absent from the readback instructions, previous feedback and recent public events. A missing record produces wait rather than a guessed answer. Both provider output modes use the private-record action contract under a separate pinned profile.

The offline fixture explicitly performs these diagnostic actions and is synthetic. A dashboard integration check exercises the four-decision save/readback through persistence; a context check rejects marker leakage outside private memory at readback. Final validation: 172 Python tests, five Node inspector tests and JS syntax check pass. No paid calls or image publication occurred.

To qualify live: publish/install a new candidate, select shared world and **Memory diagnostic · assigned save/readback · 4 decisions**, retain the reviewed route/native tools/256 output cap, set four decisions and closure off. Proposed total allowance: $0.10 (a cap, not expected cost). Explicit operator paid authorization remains required. Inspect accepted save, outgoing private context, and exact matching committed utterance; do not count a plausible paraphrase or a guessed marker as an exact roundtrip. Do not infer spontaneous memory use from this assigned task. Scheduled reflection remains unimplemented.

## Live diagnostic passed

Published image `ghcr.io/arod7533/ai-terrarium@sha256:dac4e950efcc3f9f563e892f7798a4a6e79ffe65c3e1a4b75a84762ff0b98f78` (source `0ab90b6`); operator confirmed installation. Operator authorized a bounded paid run through the dashboard under the $0.10 cap.

Run `e103a4b9-e84b-4d18-8e05-9ff86fd700b4` completed 4 decisions for 360 ledger microdollars ($0.00036). All four attempts settled; zero unresolved, zero reservations, zero schema failures, zero world rejections. Provider OpenRouter, Mistral Small 3.2 / DeepInfra FP8, native tools, 256 output tokens, version `shared-memory-diagnostic-v1`.

Scorer results, each stage exact:

1. Save accepted: decision 1 proposed `update_private_record` with text `diagnostic-seed-cedar-17`; result `private_record_updated`.
2. Persisted text exact: record shows `revision: 1, text: "diagnostic-seed-cedar-17"`.
3. Owner-only exposure: marker appears 0× in agent_2 and agent_3 contexts; in agent_1's decision-4 context it appears exactly once, only at `.private_record.text`.
4. Readback instruction does not repeat the marker; it directs speak-from-record or wait, forbidding guessing.
5. Committed utterance exact: decision 4 spoke `diagnostic-seed-cedar-17`, committed as a public event.

Diagnostic findings empty; all finish reasons `tool_calls`. Mean latency 727 ms.

This qualifies the live mechanism: the model can save exact text and retrieve it in a later turn through the private channel only. It does not establish spontaneous memory use, continuity improvement, or identity. Combined with the 18-decision continuity smoke (zero spontaneous updates when remembering costs a turn), the open question is whether the turn-cost design suppresses use. The two candidate directions remain: keep optional memory and compare models, or implement scheduled reflection as a material scheduler change. No further inference authorized.
