# Terrarium

A small, auditable platform for studying what LLM agents can do together in a persistent world. It is a learning and portfolio project; meaningful social emergence remains unproven.

## Current focus

Qualify comprehension and short action sequences before expanding the simulation. The new delivery diagnostic is offline only: scripted results test the harness, not model intelligence. No further paid inference or deployment is authorized.

- [Current state](docs/CURRENT-STATE.md)
- [Bounded live-test integration and preview command](docs/DELIVERY-LIVE-RUN.md)
- [Agreed development plan and live-test proposal](docs/PLAN.md)
- [Architecture](docs/architecture/README.md)
- [Experiment results and limitations](docs/RESULTS.md)
- [ZimaOS operation](docs/ZIMAOS-APP.md), [setup](docs/ZIMAOS-SETUP.md), [read-only inspection](docs/ZIMAOS-INSPECTION.md)
- [Optional automatic ZimaOS updates](docs/ZIMAOS-UPDATES.md)
- [Architecture decisions](docs/adr/README.md)

## Local checks

```sh
uv sync --locked
uv run --locked pytest -q
node --test tests/web-inspector.test.cjs
node --check src/terrarium/web/app.js
uv run --locked python scripts/check_delivery_diagnostic.py
```

The diagnostic prints a JSON report with exact courier contexts and effect-based scores. It uses a temporary SQLite database, reopens it during execution, verifies read-only replay, and makes zero network/model calls.

## Boundaries

Python enforces physics; models propose typed actions. Speech is not proof of an effect. Recorded replay performs no inference. Budget reservations and uncertain dispatch remain separate from world commits. Historical evidence is preserved; incompatible hosted histories must not silently resume under changed source.

Historical plans live under [docs/archive](docs/archive/README.md). They explain past decisions and do not define current priorities.
