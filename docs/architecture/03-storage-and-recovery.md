# Storage and recovery

One SQLite database contains two related histories: inference attempts describe requests and billing; decisions describe what the world actually executed. Neither a successful request nor a terminal log line means a world action committed.

## Implemented data model

```mermaid
erDiagram
    runs ||--o{ decisions : contains
    runs ||--o| inference_runs : configures
    inference_budgets ||--o{ inference_runs : "monthly budget reference"
    inference_budgets ||--o| inference_runs : "unique run budget reference"
    inference_runs ||--o{ inference_attempts : contains
    inference_attempts ||--o{ inference_audit : records
    runs {
        text run_id PK
        text manifest
        text state
        integer cursor
    }
    decisions {
        text run_id PK,FK
        integer decision_id PK
        text record
        text state_hash
    }
    inference_budgets {
        text budget_id PK
        integer cap
    }
    inference_runs {
        text run_id PK,FK
        text month_budget FK
        text run_budget FK
    }
    inference_attempts {
        text attempt_id PK
        text run_id FK
        integer decision_id
        text request
        integer reserve
        text status
        text response
        integer actual
        real latency_ms
    }
    inference_audit {
        integer id PK
        text attempt_id FK
        text event
        text detail
        text created_at
    }
```

Decision records link to attempt IDs inside JSON, checked by application code at world commit; there is no SQL foreign key from that JSON field. Run/decision pairs are unique in both histories. World state and the cursor are materialized values checked against recorded transitions during replay.

## Attempt state machine

```mermaid
stateDiagram-v2
    [*] --> prepared: Reserve funds and save exact request
    prepared --> dispatched: Commit marker before invoking provider
    dispatched --> dispatched: Timeout or process death; retain hold
    dispatched --> settled: Persist response and actual cost
    dispatched --> overrun: Actual cost exceeds reservation
    settled --> settled: Reuse saved response without resending
    note right of settled
        A saved routing pause reason still blocks
        execution and new budget admission.
    end note
    note right of overrun
        Actual cost is retained.
        No automatic override is implemented.
    end note
```

`dispatched` means “may have been sent,” not “confirmed received.” A crash immediately after the marker can pause a request that never reached a provider. That conservative false positive is preferable to guessing that a potentially billed request is safe to resend.

Money is integer microdollars. Admission includes settled charges and outstanding reservations against both run and shared monthly caps. Settlement releases unused reservation; it does not erase actual charges for rejected actions. The accounting month is explicitly configured, with no automatic rollover yet.

## Recovery decisions

| Persisted evidence after restart | Safe next step |
|---|---|
| Prepared attempt, no dispatch marker | Dispatch the persisted request |
| Dispatch marker, no settled response | Pause and reconcile; keep reservation |
| Settled permitted response, no world decision | Validate and commit using that response |
| Committed world decision | Continue after the cursor; do not apply it again |
| Overrun or saved routing pause | Keep billing evidence and stop execution |

**Resume** performs new work after committed progress. **Replay** reads recorded state transitions with no provider or reducer calls, checking sequence, state linkage, hashes and materialized state/cursor. Hashes detect drift; they are not protection against someone rewriting both the database and hashes.

Abrupt child-process tests cover inference and world transaction boundaries. They do not establish NAS power-loss durability, backup/restore correctness or safe schema upgrades. The runtime is designed for one authoritative writer on local storage. Operator resolution is limited to the existing explicit settlement API; a complete recovery UI or CLI is not implemented.

Interview takeaway: local atomicity and stable identities prevent partial/duplicate world effects; they cannot prove exactly-once external billing.
