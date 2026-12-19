# ADR 009 — Gate durable execution on an embedded DBOS pilot

Status: **Not performed** — DBOS pilot was never executed. Kept for historical reference.

**Note:** The DBOS pilot described in this ADR was never performed. The project proceeded with explicit recovery mechanisms instead. This ADR is retained for historical reference only. See `docs/releases/0.2/README.md` for the actual 0.2 implementation approach.

## Decision

Use the minimal Python runner with SQLite for 0.1. DBOS Transact (MIT), embedded with file-backed SQLite, is the first pilot for crash-recoverable unattended execution in 0.2 or before the first unattended multi-generation run. No dedicated orchestrator, Conductor, distributed workers or Postgres by default. The [architecture review](../ARCHITECTURE-REVIEW.md) documents the independent scores and adoption tests. If the pilot fails, keep minimal explicit resume; do not write a general workflow framework.

## Boundaries

DBOS would own workflow progress only; the Terrarium-owned SQLite transaction is authoritative for world state, immutable domain events, cursor and billing ledger. Logical turn IDs prevent duplicate committed world effects, even when workflow bookkeeping and world state persist separately. Replay uses domain events only; it opens no provider calls. Pin workflow version, executor identity and DBOS dependency for recovery tests. Avoid storing sensitive or large payloads in workflow metadata.

Reserve cost and persist a unique attempt plus dispatch marker before external dispatch; persist result and reconcile before applying the turn. Uncertain dispatch pauses the run and retains the reservation. Never assume workflow step retries can prove whether the external LLM billed the request. Do not silently change models or resend an unresolved attempt.

## Exit gate

Run the same 600-decision scripted fixture on the ZimaOS target. Compare crash/recovery boundaries, final hash, replay, startup recovery, backup/restore and upgrade behavior, idle/peak RAM, disk and operational burden. Require no duplicate effects, speculative redispatch or paid calls; no additional required service; and a real reduction in lifecycle/recovery code without materially reducing NAS headroom. Record the observed evidence before adoption. Only then consider unattended execution.
