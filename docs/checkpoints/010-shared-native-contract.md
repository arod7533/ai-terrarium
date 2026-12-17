# Checkpoint 10: diagnose actual native-tool failures before changing policy

Direct read-only inspection on December 17, 2026 retrieved the first live 0.2 smoke, run `2246e796-fda3-411d-bbaa-3568daadfcd4`. It is operator-paused after 15 decisions: six valid waits and nine malformed outputs; cost 1,880 microdollars ($0.001880), no unresolved attempts or reservations. Every agent has two valid waits and three invalid outputs. Waiting is valid; none of these results demonstrates cooperation or exploration.

All nine failures called wait with incomplete JSON copying the observation envelope into arguments. Wait takes `{}`. All nine reported 256 completion tokens, although finish_reason was tool_calls, not length. This is consistent with malformed output reaching the configured bound; it does not prove the gateway's truncation semantics. Successful wait responses also reported variable token use, so usage counts must not be inferred from visible argument length. Stored public output is the evidence; hidden reasoning is neither requested nor reconstructed.

## Candidate correction, not live proof

The shared adapter had overwritten the original explicit empty-wait guidance with a generic native-tool instruction. The candidate restores explicit parameter-only instructions, prohibits observation envelopes/kind inside arguments, and supplies semantic descriptions for each action. Required tool choice, validation, output allowance and world physics are unchanged. No malformed JSON is repaired into a wait, no historical effect or cost is rewritten, and no extra corrective inference is sent.

Native shared profiles are now `openrouter-shared-v2-tools`. Structured shared profiles and original 0.1 profiles are unchanged. Old shared native runs cannot silently resume with the new request policy; preserve the paused run as evidence and use a new bounded run for qualification. A new prompt can still fail. Do not declare the defect solved until actual responses have been inspected.

159 offline tests pass. The observed decision-4 argument/usage excerpt is retained in a regression fixture; transport and identity envelopes are synthetic. The test exercises the SDK, response settlement and world transaction, proves a malformed response remains billed invalid with unchanged physical state, then applies a genuine wait on the next actor's turn. Additional tests preserve old-profile refusal, evidence-only token-limit diagnostics and inspection of malformed native envelopes. Independent review caught a diagnostics crash on null tool calls; defensive shape handling and an end-to-end SDK/SQLite/dashboard regression corrected it. These establish parser/runtime behavior and rendered request intent, not empirical prompt effectiveness.

## Inspection workflow

The operator installed restricted read-only SSH access, so future runs can be retrieved directly without copying UI records. [The inspection guide](../ZIMAOS-INSPECTION.md) documents the standard-library client and its boundaries. The private dashboard also displays evidence flags. The client's local diagnostics work with older app images. No general shell, write endpoint or provider key access is needed.

After candidate deployment, a fresh six-decision native run can test two turns per agent before committing to a longer qualification. This is a separately authorized paid test, not an automatic action. Keep the earlier run paused and compare counts, exact argument output, billed tokens/latencies and costs. Valid waits alone satisfy format but do not prove interesting behavior.
