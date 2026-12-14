# ADR 002 — SQLite event log and checkpoints

Status: Proposed

## Context
Worlds must survive restarts, persist across generations, support replay and eventually fork without rewriting history.

## Decision
Use SQLite on persistent local storage with WAL, foreign keys, migrations and one authoritative writer. Store versioned events, materialized current state, checkpoints, agent records, memory, run configuration, inference attempts, budget ledger and publication cursor. Each successful turn transaction commits events, state and scheduler position atomically. Events have monotonic sequence IDs within a world, actor ID, generation, simulation turn, source, schema version, payload and timestamp. Keep model request/result records separately from the public projection. Record external call attempts, reservations and a dispatch marker before sending. Settle and persist provider results separately before world execution. A dispatch that might have reached the vendor pauses for reconciliation; a unique logical turn ID guards against duplicate committed effects. Framework checkpoints are not the domain ledger, and separate database files do not provide cross-file atomicity. See [ADR 009](009-durable-execution.md). Replays use recorded events, not new inference. Following the [prior-art replay failures](../research/PRIOR-ART.md), pin exact source/image and versioned input/checkpoint hashes, and verify complete authoritative state, not merely rendering or metrics, from the same sanitized replay projection where it contains enough state. Otherwise check the authoritative input privately and explicitly validate public projection correctness without exporting hidden state. Checkpoints include scheduler and RNG state, model/prompt versions and all world state; forks retain parent and checkpoint identifiers but use independent future event streams and budgets.

## Alternatives
PostgreSQL, a distributed event broker, mutable snapshots only, or flat logs without transactions.

## Consequences
Low operating overhead; concurrent writes limited. Backups must use SQLite backup facilities or a consistent stopped snapshot, not blindly copy an active WAL database. Deleted in-world artifacts remain in operator audit history but are inaccessible to inhabitants and excluded from their retrieval indexes.

## Validation
Replay state hash matches committed state; kill/restart during action execution; restore backup; fork leaves parent unchanged. No duplicate inventory effects after retries.
