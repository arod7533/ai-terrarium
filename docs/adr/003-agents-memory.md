# ADR 003 — Agent isolation, memory and generations

Status: Proposed

## Context
We want to distinguish short-term context, private retention and intergenerational cultural transmission.

## Decision
Each inhabitant has unique identity, location, inventory, recent observed events and optional bounded private notebook. Context builder includes only authorized current observations and memories. Begin with last eight observed events and optional 500-token notebook; physical public notes exist in both conditions. Retire all three agents after 120 decisions, create fresh identities and reset their private state, preserving world and artifacts. Run five generations by default; pause and extend explicitly. Initial inhabitants are not told to leave a legacy. The [preregistered comparison](../research/RESEARCH-QUESTIONS.md) is proposed: matched physical state, readable versus masked public artifacts at turnover, scoped provider sessions/caches and context reset, and verified exposure versus action. Preserve private audit history without surfacing it to successors. Later experiment with overlapping lifetimes, explicit mortality awareness, FTS5, semantic embeddings, hybrid retrieval, reflection and persona cards. Keep private and public retrieval scopes separate, and invalidate indexes when world access changes.

## Alternatives
Full transcript in every prompt, shared omniscient memory, automatic inheritance of all notebooks, vector database from day one.

## Consequences
Bounded context and cost; agents may forget useful information. Retrieval is a new experimental variable rather than a hidden baseline behavior. Operator history is not automatically accessible to inhabitants.

## Validation
Test memory isolation, token bounds, generation reset, artifact persistence and retrieval permissions; compare replicated baseline and notebook runs.
