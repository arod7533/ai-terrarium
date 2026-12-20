> Architecture reference; some release-status descriptions below are historical. Use [current state](../CURRENT-STATE.md) for implementation status and [the plan](../PLAN.md) for next work.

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

Release 0.1 is complete. One agent can move or wait between two rooms. The CLI supports scripted and fake-provider runs; the private ZimaOS app supports bounded hosted runs through OpenRouter, explicit pause/resume and history inspection. Both structured-output and native-tool live smokes completed, and the operator verified history across restart. See the [release evidence and limitations](../releases/0.1/README.md).

The scripted CLI bypasses inference accounting. The fake provider exercises the shared inference lifecycle with synthetic responses and prices. Hosted runs use the same lifecycle with actual provider responses and recorded billing. Automated tests replace hosted HTTP; live smoke evidence is recorded separately.

The 0.2 candidate implements three-agent round-robin scheduling, object ownership, local speech and public notes through versioned shared-world rules. Its hosted contracts are tested with mocked HTTP; live 0.2 verification is pending. Private notebooks, RAG, narrator and static public viewer remain planned. Stored operator history is not automatically exposed as agent memory.

## How these docs fit together

These guides explain the current structure. [ADRs](../adr/README.md) capture decisions and alternatives, many still proposed. [Checkpoints](../checkpoints/archive/005-provider-adapters.md) capture implementation evidence and learning. The [current plan](../PLAN.md) defines the next development gates. A diagram of a planned feature is labeled **planned** and is not implementation evidence.

The [independent review and resolution](../reviews/2026-12-13-implementation-review.md) and [hardening checkpoint](../checkpoints/archive/006-review-hardening.md) show how the boundaries were challenged and corrected after the initial implementation.

When changing a component boundary, transaction, state machine or agent context policy, update the relevant diagram and explanation with the code. Keep a short limitation next to any guarantee.
