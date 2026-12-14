# Checkpoint 2: logs explain; transactions preserve

## Decision and alternatives

Use one local SQLite database with WAL, foreign keys and full synchronization. The decision record, resulting state and cursor commit in one transaction under a unique `(run_id, decision_id)` key. A run stores its initial state, versioned rules/context identifiers and exact scripted proposals. Resume refuses a configuration mismatch. JSONL remains diagnostic output: a crash after commit can prevent output from reaching a terminal, so terminal output is never authoritative.

Flat files would require coordinating writes and recovery ourselves. A workflow framework could track progress but would not replace the domain transaction. The current scripted runner holds an immediate write transaction while resolving one local decision; no external network call belongs inside it. Live inference will need a separate persisted attempt/reservation lifecycle before this transaction.

## Run and inspect

From the repository root:

```sh
# Start a named run and commit the first four decisions.
PYTHONPATH=src uv run python -m terrarium run --db world.sqlite --run-id demo --steps 4
# Continue from the committed cursor, up to the fixture's 18-decision limit.
PYTHONPATH=src uv run python -m terrarium resume --db world.sqlite --run-id demo
# Open the ledger read-only and reconstruct recorded state transitions.
PYTHONPATH=src uv run python -m terrarium replay --db world.sqlite --run-id demo
uv run pytest -v
```

Creating the same run twice fails instead of overwriting history. Resume on a completed run adds nothing. Run/resume output includes the entire committed history, not only newly executed decisions. Replay checks sequence continuity, state linkage, per-state SHA-256 hashes and agreement with the materialized state/cursor. It applies recorded state transitions; it does not rerun the reducer, script or model. Hashes detect drift, not malicious changes by someone able to rewrite the database and hashes together.

## Failure demonstration and evidence

The automated recovery test starts a child Python process and exits it abruptly with `os._exit`, bypassing normal exception cleanup. Each of three cases starts with a fresh database:

| Exit boundary | Decisions visible after restart |
|---|---|
| After ledger insertion, before state update | 0 |
| After state update, before commit | 0 |
| Immediately after commit | 1 |

All three then resume to 18 decisions, match every scripted baseline record apart from run identity, and match the final state hash. Repeating resume leaves the ledger unchanged. Other tests deny writes during read-only replay, prohibit resolver invocation during replay, reject duplicate run creation/configuration changes, and detect cursor drift.

These are scripted process-crash tests on the development machine, not NAS power-loss, storage corruption or live-provider recovery measurements. Backup/restore, schema upgrades beyond version 1, paid requests and budget enforcement remain unimplemented. Local SQLite files must not be shared across network filesystems. The SQLite `user_version` gate rejects unknown versions; it is not a general migration framework.

## Interview explanation

“I made the world update and scheduler progress atomic, so a process crash exposes either the whole decision or none of it. Resume starts after the committed cursor; a unique decision key prevents duplicate ledger identities. Replay reads the recorded history without invoking inference. This establishes local committed-effect recovery, not exactly-once external API calls. A provider might accept and bill a request before my process records the response, so that later stage needs persisted attempts and conservative reconciliation.”
