# A decision from start to finish

This sequence describes the implemented shared provider loop. Fake adapters exercise it locally; OpenRouter tests exercise it using mocked HTTP. Versioned rules select the original one-agent world or the 0.2 shared world.

```mermaid
sequenceDiagram
    participant L as Shared loop
    participant C as Context / validation
    participant A as Provider adapter
    participant I as Inference ledger
    participant D as SQLite
    participant W as World rules
    L->>D: Read committed history and cursor
    L->>C: Build current observation + previous result
    C-->>L: Allowed context
    L->>A: Render request and calculate reservation
    A-->>L: Exact request + maximum estimated cost
    L->>I: Prepare stable attempt identity
    I->>D: Transaction: check caps, reserve, save request
    L->>I: Execute or recover attempt
    alt Response already settled and permitted
        I-->>L: Return stored response; no provider call
    else Attempt prepared
        I->>D: Commit dispatch marker
        I->>A: Invoke outside database transaction
        A-->>I: Allowlisted received response evidence
        I->>D: Commit received evidence before interpretation
        I->>A: Normalize persisted evidence locally
        A-->>I: Proposal + known or unknown billing + metadata
        I->>D: Commit response and confirmed billing
        I-->>L: Return settled response, or pause
    else Dispatch uncertain or response blocked
        I-->>L: Pause; do not resend
    end
    Note over L,W: Only an accepted settled response proceeds below
    L->>C: Validate proposal schema
    C->>W: Resolve legal action
    W-->>L: New state + outcome, or unchanged state + rejection
    L->>D: Transaction: decision record + state + cursor
```

Malformed output fails schema validation before world rules run. Illegal but correctly formatted actions reach world validation and are rejected. Both preserve physical state while retaining any confirmed inference charge. In 0.2, the cursor and the scheduled actor’s feedback still advance once; a rejected action cannot stall every other agent. A legal wait also preserves physical state, but its outcome is successful.

## What ends a decision?

One proposal is resolved per scheduled decision. There is no automatic model correction loop, second acknowledgment call or activity reward. In 0.1 the next decision receives the previous outcome. In 0.2 the scheduled actor receives its own previous outcome plus its last eight witnessed events (the state retains the union of those per-agent windows, at most 24 events for three agents). The full operator history stays in the ledger. Native tool IDs are recorded, but the current adapter does not continue a full assistant/tool-message conversation after each action.

Decision IDs count scheduled world decisions. Attempt IDs identify persisted inference requests. Provider calls and model calls are separate accounting fields: fake-provider invocations are not live model calls.

## Why several transactions?

A network call cannot join our SQLite transaction. Holding a database write lock while waiting would neither make billing atomic nor eliminate an ambiguous result. We persist preparation, dispatch, received evidence and interpreted billing separately, then commit the world effect atomically. A crash after evidence persistence can recover by interpreting the saved response locally, without sending another request. The gap between settlement and world commit likewise lets recovery reuse a known response.

Full history is verified when advancing begins and when history is returned. Individual decisions read current state, cursor and the last outcome in a consistent snapshot. At commit, the reducer independently verifies the caller-supplied effect and context against current authoritative state.

The OpenRouter adapter supports structured JSON and native tools as separate configurations. Both normalize into the same proposal boundary. Its catalog support checks and mocked contracts do not prove real model behavior or exact endpoint identity.

Interview takeaway: a completed HTTP request, a valid action and a useful decision are different outcomes. Each needs its own evidence.


## Shared world (0.2 candidate)

`domain.py` selects rules from the saved rules/context version, not from provider name. `shared_world.py` derives the actor from the committed cursor and resident order. At commit, `persistence.py` independently recomputes the expected actor, local context and world effect. A caller cannot substitute another agent or a fabricated handoff. State snapshots include immutable tuple-backed residents, objects, note revisions, per-agent feedback and a bounded event window.

A note is attached to a movable object. Agents may read/write it on the local floor or in their own inventory; another agent’s held note is inaccessible until it is dropped or given. Speech is heard only by co-located residents. A move is witnessed at its origin and destination. Future arrivals do not retroactively witness past conversations. Optional closure of the B–C route occurs after decision 60, before decision 61; adjacency remains authoritative even if an agent missed the announcement.

Structured JSON and native tools have separate shared-world adapter identities, with all eight action schemas. The original 0.1 schema and prompt remain unchanged. No 0.2 model behavior is inferred from fixtures or earlier 0.1 live smokes.
