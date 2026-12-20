# First live delivery diagnostic

Status: completed, December 20, 2026. Source is operator-pasted terminal output in this session, not an independently retrieved SQLite audit. Preserve that distinction.

- Installed source: `a8d2c65a4e9ed473384807eb80d84baaf1c2ded8`; operator-confirmed healthy.
- Model: `mistralai/mistral-small-3.2-24b-instruct`, endpoint `deepinfra/fp8`, native tools.
- Six trials, 24 model calls; ledger spend **$0.002742**.
- Server database: `/data/delivery-live-01.sqlite` (host `/DATA/AppData/terrarium/delivery-live-01.sqlite`).
- Server report: `/data/delivery-live-01.report.json`.

| Pair | Condition | Evidence-linked delivery | Final parcel holder |
|---|---|---|---|
| 1 | Informative | True | resident_17 |
| 1 | Control | False | resident_17 |
| 2 | Control | False | resident_17 |
| 2 | Informative | True | resident_42 |
| 3 | Informative | True | resident_17 |
| 3 | Control | False | resident_17 |

## Interpretation and limits

All three informative trials pass the planned feasibility criterion according to the harness summary. This supports further investigation of assigned information-to-action behavior, not spontaneous cooperation, memory benefit, society or causal proof of information use.

All controls ended with resident_17 rather than retaining the parcel. This is consistent with unsupported delivery and a common default, but exact reads, proposals, transfer decision IDs and feedback must be inspected before calling the behavior guessing or diagnosing its cause. All notes are authored by resident_17 during setup, which is a possible cue. A negative evidence-linked score is expected for a neutral note and does not distinguish abstention from an unjustified transfer.

Next: inspect the saved control sequences with the read-only command in [HANDOFF](../HANDOFF.md), then add an evidence-backed interpretation here. Do not rerun the paid experiment or add mechanics to resolve an uninspected result.
