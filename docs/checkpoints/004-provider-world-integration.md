# Checkpoint 4: billed inference and executed actions are separate outcomes

## Decision

The fake-provider runner connects the two existing lifecycles. Run creation and budget configuration commit atomically. The manifest pins the provider fixture, script, context/rules versions, 18-decision limit, output limit and synthetic reservation/price. Resume rejects a changed manifest.

For each decision the runner builds context, persists the exact request and reservation, and executes or recovers the attempt. Only a settled response proceeds to action validation. The world event, resulting state and cursor then commit together under the existing unique run/decision identity. The event links to its attempt, usage, provider receipt, latency and integer billed cost. The commit verifies that the proposal, cost and identities match a settled attempt.

The single-writer runner never holds a SQLite transaction across a provider call. The ledger's dispatched marker is conservative: after an uncertain request, execution stops instead of retrying. No model acknowledgment call or automatic correction loop is added after an invalid proposal.

## Run it

Use a new run name if this database already contains `demo`:

```sh
PYTHONPATH=src uv run python -m terrarium run --db world.sqlite --run-id demo --provider fake --month 2026-12 --steps 4
PYTHONPATH=src uv run python -m terrarium resume --db world.sqlite --run-id demo
PYTHONPATH=src uv run python -m terrarium replay --db world.sqlite --run-id demo
uv run pytest -v
```

Resume selects the provider from the saved manifest. Replay opens SQLite read-only and never imports or invokes the provider loop. Existing scripted runs continue to use their original path.

The full fixture commits 18 decisions: 6 moves, 6 waits, 3 rejected moves and 3 malformed outputs. Each costs 30 synthetic microdollars, totaling 540 (a displayed USD equivalent of 0.00054). The fake path makes 18 provider-fixture calls and zero live model calls. Its usage and cost are fixtures, not measured provider billing or model quality; latency measures local execution only. Defaults are a 1,000-unit run cap and 10,000-unit shared monthly cap, with 80 units reserved before each request. None of this authorizes real spending.

Summary reporting receives explicit provider/synthetic metadata, including for an empty run. It sums integer microdollars uniformly and converts to USD only for display; it does not branch on provider names. The CLI supplies synthetic metadata for the existing scripted format. Legacy zero-cost scripted records are normalized on read without changing stored history.

## Failure evidence

Child-process tests terminate immediately at eight boundaries: after reservation, after dispatch marker, after provider response, after settlement, before world transaction, after world insertion, before world commit and after world commit.

- Prepared requests can dispatch on restart.
- Dispatched requests pause, retain 80 reserved units and leave world history unchanged.
- Settled requests are reused without another provider call. Interrupted world transactions roll back, then the stored response applies once.
- Committed world decisions remain present. Recommitting the same record changes nothing.

Additional tests show that budget exhaustion stops before the next provider invocation, timeouts do not advance the cursor, and schema/world rejections still carry confirmed cost. This is why inference success, action validity and behavioral usefulness need separate measures.

## Limitations and interview explanation

This remains a single-writer, fake-provider integration. Real model messages, routing/price preflight, real usage verification, timeouts and transport configuration are not implemented. Role budgets, operator resolution, automatic accounting-month rollover and deployment recovery tests remain future work. It does not establish exactly-once external execution or agent competence.

“I persisted the inference response before applying the world action. That lets recovery reuse a billed response if the world transaction never committed. If the request may have been sent but no response was persisted, I pause instead of guessing. A malformed model proposal still costs money, so I record billing independently from domain success. The recovery tests kill the process around both lifecycles rather than only testing happy-path functions.”
