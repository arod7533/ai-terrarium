# Context, memory and RAG

Storage, retrieval and model context are different responsibilities. Saving an event does not mean the inhabitant can see it. Operator audit history is not automatically agent memory.

## Implemented context

```mermaid
flowchart LR
    State["Current agent location"] --> Builder["Explicit context builder"]
    Previous["Previous decision outcome"] --> Builder
    Rules["Instructions and action schema"] --> Builder
    Builder --> Context["Allowed observation, exits, schema and feedback"]
    Context --> Adapter["Adapter renders provider request"]
    Adapter --> Request["Persist exact request before dispatch"]
    Audit["Full audit / billing history"] -. "not automatically exposed" .-> Boundary["Excluded from context"]
```

Currently one agent sees its room, the room label, the adjacent exit and its previous result. The context object also contains instructions, a version and the action schema. The adapter transforms these into provider messages and transport schemas. There is no transcript accumulation, private notebook, eight-event window, vector retrieval or generation reset implementation yet.

The exact wire request is stored in the inference attempt; the permitted domain context is stored in the world decision. Keeping both lets us distinguish a context-policy error from an adapter-rendering error. A fixture records context but does not prove a model attended to it.

## Planned knowledge path

Everything inside the following diagram is **planned**, rather than an installed memory/RAG subsystem:

```mermaid
flowchart TD
    Events["Observed events"] --> Recent["Bounded recent context"]
    Events --> Notebook["Private notebook, separately scoped"]
    Notes["Persistent in-world notes"] --> Eligible["Filter by access and artifact visibility"]
    Eligible --> Retrieval["Keyword baseline; optional semantic retrieval"]
    Retrieval --> Evidence["Selected records with source IDs"]
    Recent --> Assembly["Assemble within token budget"]
    Notebook --> Assembly
    Evidence --> Assembly
    Assembly --> Model["Agent decision"]
```

| Concept | Design question | Failure to demonstrate later |
|---|---|---|
| Working context | Which recent evidence fits, in what order? | Useful information drops out or is crowded out |
| Private memory | What can this identity retain, revise or delete? | Stale beliefs, contradictory summaries or cross-agent leakage |
| Public artifacts | Which physical notes can this agent read? | Operator history accidentally bypasses location/visibility rules |
| Retrieval | Which eligible records best answer the current need? | Relevant evidence is missed or irrelevant evidence ranks highly |
| Grounded use | Does the decision correctly use retrieved evidence? | Correct retrieval followed by an unsupported conclusion |
| Turnover | Which state resets versus persists? | Successors inherit private context and invalidate the experiment |

RAG supplies retrieved evidence to a model; it is not synonymous with a vector database. The plan starts with authorized records and a keyword baseline, adding vectors only if a labeled comparison demonstrates useful improvement. Permission filtering must apply to the searchable corpus and returned content, not merely the display afterward.

Future evals should score retrieval against known relevant source IDs separately from downstream action/answer quality. They should also include stale notes, adversarial instructions inside notes and inaccessible records. No such retrieval or prompt-injection evidence is claimed today.

Interview takeaway: memory retains, retrieval selects, and context engineering assembles. Each can fail independently and deserves its own test or eval.


## Explicit motivation treatments (0.2 candidate)

The original shared baseline remains unchanged. New balanced-baseline and exploration contexts share the same local observations, feedback, action schemas and native formatting; exploration alone supplies a broad curiosity motivation. Context identity is pinned separately from world physics. See [checkpoint 11](../checkpoints/011-exploration-condition.md). No private notebook or RAG is added by this change.
