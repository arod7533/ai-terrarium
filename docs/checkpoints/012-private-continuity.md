# Private continuity: offline foundation

An opt-in `shared-continuity-v1` context/state implementation adds an initially empty, actor-owned private record. `update_private_record` replaces it, consumes one scheduled decision, and accepts at most 2,000 Unicode characters (not 500 tokens). Empty text clears content. Each replacement increments a revision; previous contents remain in the operator decision ledger. The existing authoritative world transaction commits record and cursor together. No separate file, vector index, model call or database migration is needed.

This first version extends the exploration instructions, without assigned identity, role or goal. Comparison should hold those instructions constant. Updating rather than taking a world action is an explicit opportunity cost and experimental limitation. Private text is resident-authored belief/intention, not world truth or privileged instructions. Physical possession and public notes remain unchanged.

Old profiles dispatch to unchanged state/rules. This profile is currently offline-only: it is not offered by the dashboard or OpenRouter adapter. Do not select it through a hosted profile until request schemas, token reservation, normalization and restart integration have been qualified. Generation turnover and inheritance are not implemented.

Verification: `UV_CACHE_DIR=/tmp/terrarium-uv-cache uv run --locked pytest -q tests/test_private_continuity.py`. Tests cover ownership, other-agent context isolation, revision/clear, oversized/forged updates, SQLite close/reopen through the real inference/world loop, and read-only replay with no extra provider calls. Synthetic responses prove retention mechanics, not useful memory or identity development. Existing suite passed with the initial two new tests; the final persistence test passed separately.

Next: qualify the hosted contract offline, provide an explicit opt-in UI condition, and freeze a recent-context versus private-record comparison before requesting a bounded live allowance. Measure repetition and evidence-linked follow-through, not the apparent richness of self-description. No paid calls or deployment occurred.

## Hosted integration completed locally

The `private_continuity` condition is now selectable as **Exploration + private continuity · experimental**. Preflight pins a distinct context and adapter identity with initially empty private state. Both native and structured requests expose the current actor's record as user data and offer the bounded replacement action; normalization accepts the new action only for this condition. Historical profiles retain their eight-action contract. Reservation continues to use the full endpoint context bound, including private text. The normal paid authorization gate is unchanged.

The earlier offline-only restriction above is superseded by this local integration, not by live qualification or deployment. The offline dashboard fixture still uses the existing synthetic shared script; it does not demonstrate spontaneous memory use. Target deployment requires a separately published/installed candidate and is not performed here.

Final validation: 170 Python tests, five Node inspector tests, JavaScript syntax check. New mocked HTTP checks exercise both output contracts through SDK transport, persistence, exact-profile requalification, restart, normalization, revision, owner-only exposure and reservation. Dashboard checks cover explicit selection, persisted history after restart and rejection of unauthorized paid submission. Known Starlette/httpx warning remains.

## Proposed first behavioral comparison (not authorized to run)

Compare `exploration` against `private_continuity` with identical world, route, output mode, output cap, decision cap and route closure disabled. Start with an 18-decision compatibility smoke only after explicit bounded payment authorization; inspect exact requests and any updates before proposing replicated comparisons. Eighteen decisions may be insufficient for meaningful continuity, so this smoke tests compatibility, not the behavioral hypothesis.

For a subsequent feasibility comparison propose three independent matched pairs at 60 decisions each, interleaved by condition. Pin settings and declare aggregate dollar allowance before dispatch. Count private updates separately; use runs/pairs as the unit. Report repetition, evidence-linked resumption of earlier intentions, commitment outcomes where opportunities exist, unsupported claims, calls, latency and ledger cost. Freeze human labeling examples before viewing treatment results. No assigned goals, personas or rewards. A memory update is not behavioral success. This treatment bundles writable memory, memory instructions and turn opportunity cost, so it does not isolate storage alone. Do not add models, inheritance or resource mechanics in this same comparison.
