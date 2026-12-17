# Terrarium: An AI Society Simulator

**Independent agents. Persistent worlds. Evolving civilizations.**

Terrarium is an experiment in what AI agents do together and what they leave behind for the next generation.

Terrarium is a Python-based experimental platform where independent LLM agents inhabit a persistent, resource-constrained simulated world. They may communicate, act, preserve knowledge and eventually create institutions, trade and contest territory. No story is scripted; the baseline assigns no goal, reward, persona or social role.

The project is both a personal learning curriculum in applied AI engineering and a public portfolio showcase. The plan is to run the simulation privately on ZimaOS and share published histories and replays on the existing static portfolio website.

## Start here

- [Architecture diagrams and system explanations](docs/architecture/README.md)
- [Private ZimaOS offline readiness setup](docs/ZIMAOS-SETUP.md)
- [Install the ZimaOS app and use browser controls](docs/ZIMAOS-APP.md)
- [Product and system requirements](docs/REQUIREMENTS.md)
- [Architecture decision records](docs/adr/README.md)
- [Open-source architecture review and DBOS pilot](docs/ARCHITECTURE-REVIEW.md)
- [OpenRouter inference and model benchmark](docs/MODEL-STRATEGY.md)
- [Phased implementation and learning plan](docs/ROADMAP.md)
- [Experiment and evaluation protocol](docs/EXPERIMENTS.md)

## Research focus

Can useful practices and world-specific knowledge survive complete cohort replacement when only the shared world and authorized artifacts persist? This is an inspectable comparative experiment, not a claim to be the first AI society. Read the [prior art](docs/research/PRIOR-ART.md), [research protocol](docs/research/RESEARCH-QUESTIONS.md), [ten lessons](docs/research/LESSONS-LEARNED.md), [reuse decisions](docs/research/COMPONENT-REUSE.md), [differentiation and independent review](docs/research/DIFFERENTIATION.md), and [naming screen](docs/research/NAMING.md).

## Status

Release 0.1 is in progress: typed world rules, bounded 18-decision scripted/fake-provider CLIs, SQLite persistence, resume and read-only replay are implemented for Room A and Room B. A shared provider loop uses inference reservations, persisted responses and conservative dispatch recovery. A three-decision structured-output smoke completed on the private ZimaOS runner through OpenRouter/DeepInfra: three moves, three recorded dispatches and 29 microdollars in ledger cost. The first six-decision native-tool run produced three moves and three invalid outputs. Required-tool mode and remaining release checks still need live qualification. No empirical social results are claimed.

The private control app provides browser-based readiness checks, bounded run/pause/resume controls and history inspection. The operator verified ZimaOS installation, secret/storage readiness, an offline run surviving restart and the first short live structured-output run. Deployment uses a published image and digest-pinned import file. The temporary server checkout was removed; normal operation does not require a terminal or source checkout on ZimaOS.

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

For the first live-response identity mismatch, recovery and completed three-decision smoke, see [checkpoint 7](docs/checkpoints/007-live-routing-identities.md). This is a small compatibility check, not a reliability ranking or completion of every 0.1 release gate.

For the native request-contract mismatch and its correction, see [checkpoint 8](docs/checkpoints/008-native-tool-contract.md).

## Principles

- Give agents capabilities, not prescribed social outcomes.
- Python enforces world physics; LLMs propose actions.
- The observer reports evidence and never steers inhabitants.
- World state can outlive individual agents.
- Inactivity and failed experiments are valid outcomes.
- Every decision, intervention, cost and state transition is auditable.
- Public viewing never requires access to the private host or incurs inference costs.
