# Bounded live delivery diagnostic

Status: implemented locally and tested against mocked HTTP. No live catalog lookup, paid call, publication or deployment performed. Paid execution remains a separate approval.

## Behavior and limits

Six fresh trials, three matched informative/control pairs; 16 world decisions per trial. Only courier decisions 7, 10, 13 and 16 can call the hosted provider. Setup and stationary recipients use recorded zero-cost scripted proposals. The actual SDK request contains only the built courier payload, not operator setup, evaluator target, or manifest. Native tools and structured output are separately tested; temperature is pinned to zero and requires advertised support.

The existing ledger reserves before dispatch, stores receipts before interpretation, and commits effects atomically. Each trial cap is 41,666 microdollars; six trial caps sum to $0.249996. The dedicated batch ledger also has a $0.25 monthly admission cap. All 24 conservative request reservations must fit before any run is created. Admission limits cannot guarantee against a provider billing beyond its qualified rates; such an overrun is recorded and stops execution. This dedicated local ledger does not reconcile other ZimaOS/provider spending.

Any transport uncertainty, routing/usage verification pause, expired rate card or budget failure stops the entire batch. There are no automatic retries and no CLI resume. A fresh database is required; a partial database must be retained for reconciliation, not deleted and rerun. Actual paid attempts remain in SQLite even when no world effect commits. Read-only replay sends no requests.

## Preview command (catalog lookup only, zero inference)

Choose the actual approved model and exact endpoint, current price ceilings in USD per token, and an explicit credential file. No environment variable, saved server secret or credential is discovered implicitly. The same command will requalify current catalog identity, capability and rates every time.

```sh
uv run --locked python scripts/run_delivery_diagnostic.py \
  --api-key-file /path/to/openrouter-key \
  --model MODEL_ID --endpoint EXACT_ENDPOINT_TAG \
  --prompt-ceiling USD_PER_INPUT_TOKEN \
  --completion-ceiling USD_PER_OUTPUT_TOKEN \
  --preview-file /tmp/delivery-qualified-preview.json
```

Preview prints a short summary and saves the full profile and representative pre-read courier request to a fresh file. It contacts the catalog but makes no inference requests. Compare with the [walkthrough](DELIVERY-WALKTHROUGH.md). Historical routing/pricing is not current qualification.

## Paid execution (after separate approval)

Repeat the qualified command with a new preview filename, adding:

```sh
--execute --db data/delivery-live.sqlite
```

Create the `data` directory first if necessary. Existing database, preview and report files are refused. Execution prints a compact trial summary; the database and adjacent `.report.json` retain full evidence. Report delivery success separately from control abstention and correct guesses. Even three informative successes establish only feasibility, not culture, spontaneous cooperation or a causal estimate.

## Local verification

`tests/test_delivery_live.py` exercises actual SDK rendering/parsing through HTTPX mock transport for native and structured modes, exact dispatch counts, zero-cost scripted turns, payload isolation, temperature, real SQLite replay, uncertain dispatch, routing drift, expensive reservation rejection, invalid profile/turn rejection, and preview-only CLI behavior. Fixture responses are scripted and do not establish model comprehension.
