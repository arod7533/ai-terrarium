# ADR 005 — Independent observer, evaluation and narrative UX

Status: Proposed

## Context
A public-facing narrative should be compelling without manufacturing drama or confusing generated explanations with evidence.

## Decision
Use a read-only observer over committed event records. Prototype a bounded LangGraph OSS observer in 0.2.1, after replay exists: load committed events, propose typed findings, validate evidence, and route uncertainty to optional human review. Checkpoint only the observer workflow when a review requires it; never use graph state as domain truth. Run locally on demand, using the existing budget ledger. Neither hosted LangSmith nor an extra service is required. Full 0.5 narration may run approximately every 20 turns and at generation boundaries, separately from inhabitant context. Store summaries and tags with evidence event IDs, evaluator version and uncertainty; never feed observer interpretations to agents. Distinguish dialogue, declared intention, proposed action, actual outcome and retrospective interpretation. No hidden chain-of-thought collection. Use pytest and structured JSON in 0.1. Add OpenTelemetry-compatible correlation and later OTel export as trace needs grow. Use deterministic metrics before calibrated semantic judges. Pydantic Evals is the first optional offline harness, DeepEval an alternative only if a demonstrated metric needs it. No trace UI is required; any private Phoenix pilot needs an explicit license review and redacted spans. Do not run two equivalent eval or trace backends. Narrative-first HTML feed, chronology, playback, artifact history and technical inspector; no graphical avatars required.

## Alternatives
Narrator that directs world events, generated story in lieu of event log, mandatory reasoning fields in baseline, uncalibrated judge scores treated as facts.

## Consequences
The observer cannot spend the simulation's reserved allowance or affect its turn schedule. Count judge errors, abstentions and missing evidence separately; do not relabel them as passes. A public report must never trigger inference. Narrator may miss or misinterpret patterns; evidence links and manual review are necessary. Evaluation calls add cost. Explicit intention fields are optional and may alter behavior, so test separately.

## Validation
Observer cannot mutate world or leak into prompts. Each summary references valid events; event existence is necessary but not sufficient. Compare against a deterministic report and human-labeled examples: true handoff, claimed but unexecuted handoff, and ambiguous evidence. Measure evidence support, abstention/review and costs. Review controls only observer publication, never simulator progression. Publish representative outcomes, including inactivity and failed experiments.
