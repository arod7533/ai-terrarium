# ADR 011 — Versioned sequential shared-world turns

Status: Implemented in the 0.2 candidate; live qualification pending.

Three agents share one authoritative state and take turns in resident order, selected by the committed cursor. A rejected or malformed proposal consumes a turn; transport uncertainty pauses without committing one. The scheduler is ordinary deterministic code, not another agent or a workflow framework. Parallel calls/stale-state reconciliation are unnecessary for this first shared-world experiment.

Keep `rooms-v1` unchanged. Add explicit `shared-v1` rules/context and separately versioned structured/native provider manifests. A small domain dispatcher selects the state type and resolver; inference accounting remains provider-neutral. Both worlds use the existing atomic effect/cursor transaction, persisted-response recovery and read-only replay. No automatic conversion of old histories or adapter profiles.

Use typed immutable records for residents, objects, notes, feedback and witnessed events. Object position is exactly one room or known holder. Transfers require possession and co-location. Speech and note text are attributed data, not commands or proof of a physical effect. Notes use stable object identity plus author/revision; historical content remains in decision records. Current state retains the union of each resident’s last eight witnessed events (at most 24 for three agents), and one last outcome per actor. This bounds context/state growth without exposing remote or private operator history.

Speech is a separate action for the first 0.2 contract, rather than adding a second optional utterance to every action. This keeps the action and event boundary small; combining actions and utterances would be a new explicit schema version.

Optional closure is a pinned starting-state schedule, applied after turn 60 in the same world transaction. It cannot be requested by a model or public viewer. Baseline runs leave it disabled.

Retain explicit operator resume. ADR 009's target DBOS comparison is not executed here; it remains required before claiming unattended operational readiness. Do not add DBOS as a dependency or claim the comparison passed. The candidate introduces no new service, graph framework or publication integration.
