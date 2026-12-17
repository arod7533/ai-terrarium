# Checkpoint 9: shared state and explicit scheduling (0.2 in progress)

The first 0.2 slice is an offline deterministic domain model in `shared_world.py`. It is now connected to the shared SQLite/inference lifecycle, versioned OpenRouter profiles, the CLI and dashboard. Automated hosted tests use mocked HTTP; target/live verification remains pending. Released 0.1 histories and schemas keep their existing semantics.

Three agents start in Room A with six objects. Rooms form a chain A ↔ B ↔ C, so naming Room C from Room A is well-formed but illegal. Agents see their room, exits, co-located residents, floor objects and their own inventory. Remote positions and other inventories are not exposed. No roles, goals, finite resources, narrator or private notebook have been added. The implemented context includes bounded witnessed events and each actor’s last result.

## Decision and alternative

Use sequential round-robin scheduling derived from the world cursor. Each resolved proposal produces a new state and attributed outcome. Frozen Pydantic records with tuple collections prevent accidental nested list mutation. Object position is either a room or a known holder, never both; giving requires possession and a distinct co-located recipient. Claims cannot transfer ownership.

Concurrent model calls would require a policy for stale observations, conflicting pickups and fairness. They are unnecessary for the first shared world. Sequential decisions let each agent observe the effects committed before its own turn. The cursor advances on waits, rejected actions and malformed proposals. A transport failure pauses outside the reducer, without consuming a committed turn.

## Failure evidence and verification

Tests exercise a contested pickup, subsequent valid handoff and drop; an attempted remote transfer; a nonadjacent move; invented objects and malformed proposals; invalid ownership at state construction; observation isolation; immutable input; serialized state/cursor reconstruction; and an 18-turn schedule with a carried object. These prove deterministic domain behavior. Subsequent process-death tests cover preparation, uncertain dispatch, settlement and world commit; neither set proves multi-agent live competence.

State, outcome and cursor now commit together through the existing store and ledger, with authoritative actor/context/effect validation. Separate rules/context/adapter versions preserve 0.1 semantics. Speech is a local event; notes attach to movable objects with author and revision. Reading returns the note to the actor; writing a claim never changes ownership. The [candidate run guide](../releases/0.2/README.md) records verification and remaining gates.

Interview explanation: “The scheduler chooses an actor from committed progress, not from model text. The reducer enforces possession and co-location against shared state. This prevents two agents from claiming the same object, while local observations prevent operator history from becoming omniscient context. Durability is a separate integration step that must commit state and scheduling progress together.”
