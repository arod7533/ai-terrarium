# Terrarium: An AI Society Simulator

**Independent agents. Persistent worlds. Evolving civilizations.**

Terrarium is an experiment in what AI agents do together and what they leave behind for the next generation.

Terrarium is a Python-based experimental platform where independent LLM agents inhabit a persistent, resource-constrained simulated world. They may communicate, act, preserve knowledge and eventually create institutions, trade and contest territory. No story is scripted; the baseline assigns no goal, reward, persona or social role.

The project is both a personal learning curriculum in applied AI engineering and a public portfolio showcase. The plan is to run the simulation privately on ZimaOS and share published histories and replays on the existing static portfolio website.

## Start here

- [Product and system requirements](docs/REQUIREMENTS.md)
- [Architecture decision records](docs/adr/README.md)
- [Open-source architecture review and DBOS pilot](docs/ARCHITECTURE-REVIEW.md)
- [OpenRouter inference and model benchmark](docs/MODEL-STRATEGY.md)
- [Phased implementation and learning plan](docs/ROADMAP.md)
- [Experiment and evaluation protocol](docs/EXPERIMENTS.md)

## Research focus

Can useful practices and world-specific knowledge survive complete cohort replacement when only the shared world and authorized artifacts persist? This is an inspectable comparative experiment, not a claim to be the first AI society. Read the [prior art](docs/research/PRIOR-ART.md), [research protocol](docs/research/RESEARCH-QUESTIONS.md), [ten lessons](docs/research/LESSONS-LEARNED.md), [reuse decisions](docs/research/COMPONENT-REUSE.md), [differentiation and independent review](docs/research/DIFFERENTIATION.md), and [naming screen](docs/research/NAMING.md).

## Status

Planning only. No implementation, experiments or empirical results are claimed. Proposed defaults are subject to validation in early releases.

## Principles

- Give agents capabilities, not prescribed social outcomes.
- Python enforces world physics; LLMs propose actions.
- The observer reports evidence and never steers inhabitants.
- World state can outlive individual agents.
- Inactivity and failed experiments are valid outcomes.
- Every decision, intervention, cost and state transition is auditable.
- Public viewing never requires access to the private host or incurs inference costs.
