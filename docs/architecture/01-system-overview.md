# System overview

Terrarium separates choosing an action from enforcing its effects. A provider proposes; Python validates and executes; SQLite preserves the authoritative history.

## Implemented components

```mermaid
flowchart TD
    CLI["CLI: runner.py"] --> Script["Scripted fixture path"]
    CLI --> Fixture["Fake adapter: fixtures.py"]
    API["Python API / mocked HTTP tests"] --> OR["OpenRouter adapter: providers/openrouter.py"]
    UI["Private control page: dashboard.py"] --> Loop
    UI --> OR
    Fixture --> Loop["Shared decision loop: provider_loop.py"]
    OR --> Loop
    Loop --> Context["Context and validation: decisions.py"]
    Loop --> Ledger["Inference ledger: inference.py"]
    Ledger --> Adapter["Selected provider callback"]
    Adapter --> Result["Proposal, usage, receipt, metadata"]
    Result --> Ledger
    Context --> World["World rules: world.py"]
    Loop --> Store["World commits and replay: persistence.py"]
    Script --> Context
    Script --> Store
    Ledger --> DB[("One SQLite database")]
    Store --> DB
    CLI --> Output["Diagnostic JSONL and summary"]
```

Arrows show calls/data dependencies, not deployment services. These are Python modules in one process, not microservices. The OpenRouter callback is the only implemented hosted-inference boundary; current tests replace its HTTP transport. The CLI selects only scripted or fake runs.

| Component | Owns | Failure it helps contain |
|---|---|---|
| [decisions.py](../../src/terrarium/decisions.py) | Allowed context, typed action validation, outcome construction | Arbitrary operator data entering prompts; malformed actions reaching world rules |
| [world.py](../../src/terrarium/world.py) | Legal state transitions | A well-formed move inventing Room C or mutating the input |
| [provider_loop.py](../../src/terrarium/provider_loop.py) | Bounded decisions and sequencing the lifecycle | Applying a proposal before billing/response persistence |
| [providers/base.py](../../src/terrarium/providers/base.py) | Provider protocol and normalized result | Provider wire formats spreading into domain code |
| [providers/openrouter.py](../../src/terrarium/providers/openrouter.py) | HTTP request format, catalog preflight, reservation estimate, response normalization | Silent fallback, unsupported parameters, missing billing evidence |
| [inference.py](../../src/terrarium/inference.py) | Reservations, dispatch markers, settlement and admission pauses | Duplicate paid dispatch after an uncertain request |
| [persistence.py](../../src/terrarium/persistence.py) | Verified atomic world commits, bounded snapshots, cursor, replay and read-only accounting summaries | Fabricated effects, partial world updates or duplicate decision identities |
| [fixtures.py](../../src/terrarium/fixtures.py) | Scripted proposals, synthetic prices and injected failures | Test behavior becoming a hidden production policy |
| [dashboard.py](../../src/terrarium/dashboard.py) | Authenticated private controls, one worker, persisted operator status and explicit run requests | Startup triggering spending, concurrent app workers or lost operator run status |

## Trust boundaries

The provider cannot write world state. Even strict structured output is only a proposed action. Native tools expose `move` and `wait`, not a shell or arbitrary Python execution. World state changes only after runtime checks and a local transaction.

Secrets belong to the transport client. The application does not read a key automatically, and persisted request envelopes omit authorization headers. Private records are not ready-made public exports; publication filtering remains planned.

The private ZimaOS app packaging is implemented but awaits target installation verification. The static public viewer remains planned. The current diagrams do not claim either system is deployed.

Interview takeaway: adapters own provider differences; domain code owns physics; the ledger owns admission; storage owns committed effects. A framework or a model response does not replace those responsibilities.
