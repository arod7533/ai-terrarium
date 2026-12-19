# Checkpoint 3: a database retry is not a provider retry

## Decision

The inference ledger is a separate lifecycle from a committed world decision, in the same local SQLite database. It does not yet drive the simulation or contact OpenRouter. `InferenceLedger` creates additive, namespaced tables without changing the existing world schema. Its API configures a shared accounting-period budget and a per-run budget, reserves funds, dispatches a provider callback, and persists the response and confirmed usage. Existing world-only databases remain usable. Initialize this API only on a writable store.

This checkpoint records the initial implementation. The subsequent [hardening checkpoint](006-review-hardening.md) adds schema-versioned migration, isolated synthetic/hosted budgets, received-evidence persistence and run-wide accounting. The integrated loop and mocked OpenRouter adapter now exist; live operation remains unqualified.

Money uses integer microdollars: 1,000,000 units = $1. Floating-point arithmetic is unsuitable for admission accounting. Caps are immutable once configured. The caller explicitly supplies the accounting month; automatic rollover and cross-month runs are not supported yet. Role and token/call/runtime limits remain future gates.

## Attempt lifecycle

| State | Meaning | Recovery |
|---|---|---|
| prepared | Exact request and maximum cost reserved; not dispatched | May dispatch this same persisted request |
| dispatched | Marker committed before invoking provider | Pause; request may have reached provider |
| settled | Receipt, response, actual cost and usage persisted | Return saved response without invoking provider |
| overrun | Actual billed cost exceeded reservation | Retain actual cost and block the affected budgets |

Admission runs in an immediate transaction, checking reservations plus settled charges against both caps. The dispatch marker also commits before leaving SQLite. The provider call runs outside all database transactions. A unique run/decision identity prevents creating another attempt for the same decision. A reused attempt ID must have exactly the same request, reservation and decision identity.

A timeout is ambiguous even if no response arrives. A process may also die after writing the dispatch marker but before sending anything. We accept that false-positive pause instead of risking duplicate paid calls. Any dispatched or overrun attempt blocks new admission against its run and shared monthly pool. This is intentionally conservative for the single-writer prototype.

Explicit `settle(..., evidence=...)` supports reconciliation using a provider receipt. It does not retry the request. There is no automatic refund, skip, cancellation or new-attempt retry policy yet. Overruns stay paused pending a future operator-resolution mechanism. Provider exceptions log their type, not potentially sensitive message text.

## Try the fake provider

Use a fresh temporary database; no network or key is involved:

```sh
PYTHONPATH=src uv run python - <<'PY'
from tempfile import TemporaryDirectory
from pathlib import Path
from terrarium.persistence import Store
from terrarium.inference import InferenceLedger
from terrarium.fixtures import FakeProvider

with TemporaryDirectory() as directory:
    with Store(Path(directory) / "demo.sqlite") as store:
        store.create_run("demo")
        ledger = InferenceLedger(store)
        ledger.configure("demo", "2026-12", monthly_cap=1000, run_cap=100)
        ledger.prepare("attempt-1", "demo", 1, {"model": "fake", "max_tokens": 20}, reserve=80)
        print("Before:", ledger.budget_status("demo"))
        print("Response:", ledger.execute("attempt-1", FakeProvider(cost=30)))
        print("After:", ledger.budget_status("demo"))
PY
uv run pytest -v
```

The run starts with 80 reserved and 20 available, then settles to 30 actual, zero reserved and 70 available. These are synthetic billing units, not a provider price measurement. No world action is committed by this API.

## Failure evidence and limitations

Tests cover admission under shared and run caps, immutable attempt inputs, integer money validation, cached responses, timeout holds, explicit settlement, billing overruns and audit records. Child-process tests exit abruptly after preparation, after the dispatch marker, after the fake response and after settlement. Only the prepared case dispatches on restart; the dispatched cases pause and the settled case returns its stored response. World history remains empty throughout these inference-only fixtures.

The adapter must eventually derive a conservative reservation from a pinned price/routing policy and enforced token limits. This foundation accepts the caller's reservation; it cannot prove it bounds a real provider bill. The request envelope should include context, model, endpoint and limits, never API keys. Raw response/context records are private operator data, not public exports. Real provider metadata, receipt validation, request timeouts, token/call limits, role pools, transport retry configuration, live-action integration and operator controls remain unimplemented. No live spending is authorized or performed here.

## Interview explanation

“Atomic database commits prevent partial local effects, but cannot establish whether an external API billed an interrupted request. I persist a reservation and dispatch marker before sending, retain that hold on ambiguity, and reconcile from provider evidence. Returning a persisted response is safe; automatically resending an uncertain request is not. I measure actual charges separately from reservations and record overruns instead of silently clipping them to the planned budget.”
