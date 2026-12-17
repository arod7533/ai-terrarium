# Architecture guide

This folder explains how Terrarium works today, why its boundaries exist, and what can fail. It describes the code, rather than assuming the entire roadmap is implemented. Diagrams use Mermaid, which GitHub renders inside Markdown; compatible editor previews can render them too. The diagram source stays beside its explanation so both can be reviewed together.

Read in this order:

| Guide | Question it answers |
|---|---|
| [System overview](01-system-overview.md) | What are the components, and who owns each responsibility? |
| [A decision from start to finish](02-decision-flow.md) | How does an observation become a committed action? |
| [Storage and recovery](03-storage-and-recovery.md) | What persists, and what happens after a crash? |
| [Context, memory and RAG](04-context-memory-rag.md) | What does the agent see, and how will retained knowledge work? |
| [Tests, evals and observability](05-evidence-and-observability.md) | How do we know the system works, and how do we explain failures? |

## Current boundary

Release 0.1 is in progress. Scripted and fake-provider runs work through the CLI. The shared provider loop and OpenRouter adapter exist, with OpenRouter tested through mocked HTTP only. There is no live-provider CLI, deployed private runner, persistent agent memory, RAG, multi-agent scheduler or narrator yet.

A private FastAPI control app now provides authenticated browser controls for readiness, bounded fake/hosted runs, pause/resume and history inspection. Its tests use mocked hosted HTTP; actual ZimaOS installation and live inference are not claimed. See [the app deployment guide](../ZIMAOS-APP.md). This brings a narrow portion of the planned private UI forward for operator convenience; it does not implement the multi-agent release.

The scripted CLI is a deterministic fixture path that bypasses inference accounting. The fake-provider CLI exercises the shared inference lifecycle with synthetic prices. Hosted adapters use that shared lifecycle through the Python API; tests do not constitute live operational validation.

## How these docs fit together

These guides explain the current structure. [ADRs](../adr/README.md) capture decisions and alternatives, many still proposed. [Checkpoints](../checkpoints/005-provider-adapters.md) capture implementation evidence and learning. The [roadmap](../ROADMAP.md) describes future release gates. A diagram of a planned feature is labeled **planned** and is not implementation evidence.

The [independent review and resolution](../reviews/2026-12-13-implementation-review.md) and [hardening checkpoint](../checkpoints/006-review-hardening.md) show how the boundaries were challenged and corrected after the initial implementation.

When changing a component boundary, transaction, state machine or agent context policy, update the relevant diagram and explanation with the code. Keep a short limitation next to any guarantee.
