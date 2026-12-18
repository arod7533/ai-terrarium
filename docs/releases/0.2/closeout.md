# Supervised 0.2 closeout review — December 18, 2026

Repository reviewed at `4815928`; working tree was clean before this review. Read the handoff, roadmap, release evidence and restricted inspection instructions before changes.

## Verified now

Restricted SSH `status` returned no active run, eleven retained histories, and additive `total_runs`, `offset` and `limit` metadata consistent with the compact inspector API. Restricted inspection of `43cb67a2-57d5-4ce4-8984-b73f85fcccd1` returned completed status, 120 decisions/attempts, 13,365 ledger microdollars, zero unresolved attempts and zero reservations. Outcomes remain 85 moves, 32 utterances, two waits and one rejected note read. There were zero transfers, successful note reads or writes. This confirms persisted evidence at inspection time, not proof of a particular restart.

Local verification: 164 Python tests, five Node inspector tests and JavaScript syntax check passed. The known Starlette/httpx deprecation warning remains.

## Gate disposition

The supervised execution scope passes: bounded scheduling, legal movement/speech, rejection handling, accounting and explicit continuation were demonstrated. Behavioral outcome is weak: repetitive movement/conversation, no object manipulation or note writing, and an invented library story. Speech does not establish a library or any other world fact. This is not evidence of compelling civilization behavior.

Full release closeout remains conditional on compact inspector target verification. The forced SSH helper permits only status/run GETs; it exposes neither installed image identity nor static assets. Pagination metadata supports an updated API but cannot prove the exact digest or rendered layout. Do not broaden SSH access to resolve this.

Remaining operator evidence: confirm installed digest matches `sha256:b9e30556224745d38bfc0a3ca6102426bf0a56fc6aed0417a6c413ff52672e94` in existing ZimaOS app settings, and inspect the completed run in the UI: eight history rows, search, fifteen decisions per page, filters and single detail panel, including a narrow viewport. No paid run is necessary. No visual test or exact image verification is claimed here.

Unattended operation remains excluded pending ADR 009 and separate durability gates. No deployment, inference or publication was initiated by this review.

## Operator confirmation after review

The operator confirmed the exact compact inspector digest above and supplied a desktop screenshot of the completed120 history. The screenshot shows the compact history/search field, summary cards, filters and decision table, matching the inspected counts and cost. This closes the supervised 0.2 scope with installation confirmed by the operator and desktop rendering observed. Interactive search/filter/paging and narrow viewport behavior were not independently exercised; retain these as UI coverage limits, not claims of completed visual automation. Unattended readiness remains excluded.
