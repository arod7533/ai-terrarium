# Terrarium: An AI Society Simulator

**Independent agents. Persistent worlds. Evolving civilizations.**

Terrarium is an experiment in what AI agents do together and what they leave behind for the next generation.

Terrarium is a Python-based experimental platform where independent LLM agents inhabit a persistent, resource-constrained simulated world. They may communicate, act, preserve knowledge and eventually create institutions, trade and contest territory. No story is scripted; the baseline assigns no goal, reward, persona or social role.

The project is both a personal learning curriculum in applied AI engineering and a public portfolio showcase. The plan is to run the simulation privately on ZimaOS and share published histories and replays on the existing static portfolio website.

## Start here

- [Current state and next-agent handoff](docs/HANDOFF.md)
- [Architecture diagrams and system explanations](docs/architecture/README.md)
- [Private ZimaOS offline readiness setup](docs/ZIMAOS-SETUP.md)
- [Install the ZimaOS app and use browser controls](docs/ZIMAOS-APP.md)
- [Direct read-only inspection of ZimaOS results](docs/ZIMAOS-INSPECTION.md)
- [Product and system requirements](docs/REQUIREMENTS.md)
- [Architecture decision records](docs/adr/README.md)
- [Open-source architecture review and DBOS pilot](docs/ARCHITECTURE-REVIEW.md)
- [OpenRouter inference and model benchmark](docs/MODEL-STRATEGY.md)
- [Phased implementation and learning plan](docs/ROADMAP.md)
- [Experiment and evaluation protocol](docs/EXPERIMENTS.md)

## Research focus

Can useful practices and world-specific knowledge survive complete cohort replacement when only the shared world and authorized artifacts persist? This is an inspectable comparative experiment, not a claim to be the first AI society. Read the [prior art](docs/research/PRIOR-ART.md), [research protocol](docs/research/RESEARCH-QUESTIONS.md), [ten lessons](docs/research/LESSONS-LEARNED.md), [reuse decisions](docs/research/COMPONENT-REUSE.md), [differentiation and independent review](docs/research/DIFFERENTIATION.md), and [naming screen](docs/research/NAMING.md).

## Status

**0.1 is complete:** one agent, two rooms, typed move/wait actions, deterministic world rules, SQLite persistence, bounded inference accounting and zero-inference replay. The private ZimaOS app supports explicit run/pause/resume and history inspection. Structured-output and required native-tool live smokes each completed three valid moves; the operator confirmed live history survived restart.

See the [0.1 release evidence and reproducible replay](docs/releases/0.1/README.md) for acceptance checks, observed costs, failures and limitations. These short compatibility checks establish a working foundation, not model reliability or social results. The temporary server checkout was removed; normal operation uses the ZimaOS app. The 0.2 candidate adds three-agent scheduling, shared objects, speech and notes, scoped observations, recovery and descriptive metrics. See the [0.2 candidate verification and run guide](docs/releases/0.2/README.md); supervised 18/120-decision live checks have completed, with final closeout pending.

### Run the first checkpoint

Run `uv sync`, then `uv run pytest`. Run the scripted demo:

```sh
PYTHONPATH=src uv run python -m terrarium
```

The demo emits JSONL decision records and a summary: 6 moves, 6 waits, 3 rejected moves and 3 malformed proposals. These are deliberately scripted cases, not model performance measurements. See [the first engineering checkpoint](docs/checkpoints/001-loop-context-observability.md) for the decisions and failure modes. Learning focuses on architecture and evidence; routine implementation is assistant-led.

For persistent runs, resume/replay commands and the crash-recovery demonstration, see [checkpoint 2](docs/checkpoints/002-persistence-recovery.md).

For fake-provider billing, budget reservations and uncertain dispatch recovery, see [checkpoint 3](docs/checkpoints/003-inference-ledger.md).

For the integrated fake-provider CLI and recovery between response settlement and world commit, see [checkpoint 4](docs/checkpoints/004-provider-world-integration.md).

For the provider interface, isolated fixtures and mocked OpenRouter adapter, see [checkpoint 5](docs/checkpoints/005-provider-adapters.md).

For the independent review findings, regression fixes and measured recovery/query improvements, see [checkpoint 6](docs/checkpoints/006-review-hardening.md).

For the first live-response identity mismatch, recovery and completed three-decision smoke, see [checkpoint 7](docs/checkpoints/007-live-routing-identities.md). This records a small compatibility check, not a reliability ranking; the release closeout collects the remaining evidence.

For the native request-contract mismatch and its correction, see [checkpoint 8](docs/checkpoints/008-native-tool-contract.md).

## Principles

- Give agents capabilities, not prescribed social outcomes.
- Python enforces world physics; LLMs propose actions.
- The observer reports evidence and never steers inhabitants.
- World state can outlive individual agents.
- Inactivity and failed experiments are valid outcomes.
- Every decision, intervention, cost and state transition is auditable.
- Public viewing never requires access to the private host or incurs inference costs.
