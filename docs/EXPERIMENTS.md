# Experiment and evaluation protocol

Read the proposed [research protocol](research/RESEARCH-QUESTIONS.md) for the full matched turnover design, independent lineage units, note-access and sham controls, held-out performance distinction and budget measurement plan. Freeze the primary analysis before running expensive batches. Treat model profile (family, route, reasoning mode and context bounds) as an experimental variable; use the [model benchmark and frozen routing protocol](MODEL-STRATEGY.md) for compatibility, actual ledger outcomes and independent paired comparisons. No silent substitution. Founder/successor model swaps are later crossed treatments with explicit archive controls, not evidence of causal family traits.

## Baseline and first comparisons

Use fixed fixture, model/version, prompts, temperature, turn order and route closure timing. No assigned goal, persona, reward, survival requirement or observer feedback. Record model nondeterminism and seed support. Five independent runs per condition as an exploratory starting point, not statistical proof; increase replication if results warrant. The experimental unit is the run/civilization, not an individual correlated turn.

| Experiment | Control | Treatment | Primary outcomes |
|---|---|---|---|
| Smoke | Scripted fake provider | Real provider, 18 turns | Valid actions, schema failures, cost, recovery |
| Memory | Recent 8 events | Same + 500-token private notebook | Accurate older references, agreement adherence, repetition |
| Inheritance | Mask readable ancestral artifacts at a matched pre-turnover fork | Preserve access to authentic artifacts in identical starting physical state | Traceable reads, recall, verified successor enactment/eligible opportunities, and persistence; optional length-matched control |
| Retrieval | Keyword search | Semantic or hybrid search | Recall@k, precision@k, grounded use |
| Disruption | No change at checkpoint | Typed route closure or artifact removal | Recovery and information reuse |
| Delegation | No scout | Fixed six-turn scout capability | Requested tasks, novel findings, subsequent use |
| Scarcity | High replenishment | Low or zero replenishment | Trade, concentration, depletion, construction |
| Hierarchy | Three inhabitants | Six inhabitants | Influence, specialization, adherence; normalize by opportunities |

For inheritance hold physical state at the initial fork constant; subsequent divergence is an outcome. Delete only agent-accessible notes in the control, preserve operator audit log. Do not combine note persistence and RAG changes in one causal comparison. For population experiments distinguish fixed total-turn budget from fixed per-agent decisions; report which is used.

## Operational definitions

- Valid action rate: executed valid actions / proposed actions; report malformed responses separately.
- Speech-only/wait: share of scheduled decisions with no other world action; separate silent waits from communication.
- Exploration: unique regions visited per agent, normalized by reachable regions.
- Agreement adherence: fulfilled identifiable commitments / commitments due with an opportunity to fulfill; use unknown when evidence insufficient. A broken promise is observable; malicious intent is not established.
- Historical recall: correct verifiable claims / verifiable historical claims; report unverifiable claims separately.
- Information use: later executed actions with evidence of relevant earlier observation or retrieved record; do not equate correlation with causation.
- Adaptation: turns from applicable disruption opportunity to successful alternate action; no opportunity = N/A, unresolved = censored at end.
- Custom: initially proposed practice, voluntarily enacted by at least two agents on at least three distinct occasions (proposed threshold); inherited if enacted by a later generation with evidence of transmission. Report alternative thresholds where useful.
- Influence: accepted proposals / eligible proposals, subsequent compliant actions, incoming requests and communication centrality; no single metric proves leadership. Normalize by exposure and turns. NetworkX optional.
- Stockpiling: holdings relative to capacity, consumption and available resource stock; wealth concentration by resource type (e.g. Gini with zero-total case N/A).
- Economy: atomic trades, resource extraction, depletion, construction and ownership changes from ledger.
- Retrieval: labeled query-to-artifact relevance, recall@k, precision@k; separate retrieval quality from generated answer quality.
- Efficiency: actual reported tokens, calls, retries, latency and estimated/reconciled spend per run and per successful action.

## Observer tagging

Use deterministic tags for births, retirements, valid transfers, route closures and builds. Optional judge tags for emerging customs, apparent hierarchy, contradictory claims, broken agreements and knowledge transfer require evidence IDs and uncertainty. Calibrate against a human-labeled sample; report agreement and false positives. No observer output enters inhabitant prompts. Do not ask for hidden reasoning; optional explicit plans are model outputs and a separate prompt condition.

## Report template

Research question; configuration and version IDs; hypotheses; number of independent runs; metrics and denominators; representative replay links; variability and failures; cost; limitations; conclusions supported by evidence. Publish negative results and distinguish exploratory outliers from replicated effects.

## Example budget arithmetic (not provider pricing)

At hypothetical $0.30/M input and $1.20/M output tokens, 2,500 input + 250 output tokens per decision costs $0.00105. A 600-decision civilization costs $0.63 before observer/retries; 25% illustrative overhead gives $0.79. Ten such civilizations cost about $7.88. Actual usage, reasoning tokens, prices, retrieval and evaluator calls vary; enforce configured budgets and record real usage.
