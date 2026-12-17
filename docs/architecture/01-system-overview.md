# System overview

Terrarium runs a small simulated world and records what an AI agent does inside it. In the current release, the world contains **Room A and Room B, connected by a doorway, and one agent**. The agent can move through the doorway or wait. It has no assigned goal, reward or persona. This deliberately small world lets us inspect whether model-generated actions are valid and whether execution, billing and recovery work before adding social interaction.

You operate Terrarium through a private browser page hosted on ZimaOS. You choose a provider, a decision limit and a spending allowance, then explicitly start a run. A run is a sequence of decisions: for each decision, Terrarium gives the model its current room, available exits and the previous action’s result. The model returns either a typed JSON action or a native `move`/`wait` tool call, depending on the run’s selected response mode. The application checks that response, applies any legal effect and records the outcome before beginning the next decision.

For example, an agent in Room A can request a move to Room B. It cannot create Room C by naming it: Terrarium records that move as rejected and leaves the agent in Room A. A malformed response also leaves the world unchanged. Both can still incur a model charge, so the app records inference attempts and costs separately from successful world changes.

The installed system has three physical parts:

| Part | What runs there |
|---|---|
| Your browser | Private controls and inspection of run history; it does not hold the OpenRouter key or execute world rules |
| Terrarium container on ZimaOS | Python web app, decision loop, provider adapter and world rules; a mounted SQLite database preserves history across container restarts |
| OpenRouter and its selected model provider | External inference service that receives the constructed context and returns a proposed action plus usage/routing evidence |

The browser lets you inspect the context sent for a decision, the model’s returned proposal, the resulting world state, validation failures and recorded cost. Starting or restarting the app does not start inference. A paused run continues only when explicitly resumed. Stored history belongs to the operator’s audit trail; the model currently receives only its immediate observation and previous result, not the full history as memory.

The 0.2 candidate now adds a three-agent shared world, described in the [candidate guide](../releases/0.2/README.md). The linear flow below applies to both versions; each saved run pins its own rules. Live 0.2 verification is still pending.

The longer-term project asks how multiple agents interact and whether knowledge can survive replacement of those agents. **This release supplies the execution and evidence foundation for those experiments.** Private notebooks, RAG, richer social mechanics and public publication remain future work.

## Implemented components

Follow one decision from top to bottom. This is the normal hosted-run path; pause and recovery branches are covered in the later guides.

```mermaid
flowchart TD
    Start["1. Start a bounded run<br/>dashboard.py"]
    Observe["2. Read current state and build context<br/>persistence.py + decisions.py"]
    Reserve["3. Reserve budget and record the attempt<br/>inference.py"]
    Call["4. Ask the model for an action<br/>providers/openrouter.py"]
    Save["5. Save the response and settle known cost<br/>inference.py"]
    Validate["6. Validate the proposal and resolve its effect<br/>decisions.py + world.py"]
    Commit["7. Commit the decision, state and progress together<br/>persistence.py"]
    Next["8. Repeat from step 2 until the limit or a stop condition<br/>provider_loop.py coordinates steps 2–7"]

    Start --> Observe --> Reserve --> Call --> Save --> Validate --> Commit --> Next
```

**The model proposes an action at step 4. Python decides its effect at step 6. The effect becomes durable at step 7.**

For example, the agent sees Room A and its exit to Room B. The model proposes a move to Room B. Python checks the action format and doorway, then commits the move. If the model instead proposes nonexistent Room C, Python records a rejected decision and preserves Room A. The model call can still cost money.

Steps 3, 5 and 7 use the **same SQLite database**, but are separate transactions. A paid model request happens between them and cannot be rolled back by SQLite. That is why response accounting and world commits are separate stages.

`provider_loop.py` coordinates the sequence. These are Python modules in one app container, not separate services. The browser starts and inspects runs; OpenRouter is the external model service. For failure branches and more detail, continue to [A decision from start to finish](02-decision-flow.md).

### Where the files fit

The live app uses `dashboard.py` → `provider_loop.py`. Fake-provider runs exercise the same loop with synthetic responses. The scripted CLI bypasses inference and feeds predetermined proposals into the rules and persistence layers. These are alternative entry paths, not additional production services.

| Component | Owns | Failure it helps contain |
|---|---|---|
| [decisions.py](../../src/terrarium/decisions.py) | Allowed context, typed action validation, outcome construction | Arbitrary operator data entering prompts; malformed actions reaching world rules |
| [world.py](../../src/terrarium/world.py) | Legal state transitions | A well-formed move inventing Room C or mutating the input |
| [provider_loop.py](../../src/terrarium/provider_loop.py) | Bounded decisions and sequencing the lifecycle | Applying a proposal before billing/response persistence |
| [providers/base.py](../../src/terrarium/providers/base.py) | Provider protocol and normalized result | Provider wire formats spreading into domain code |
| [providers/openrouter.py](../../src/terrarium/providers/openrouter.py) | HTTP request format, catalog preflight, reservation estimate, response normalization | Silent fallback, unsupported parameters, missing billing evidence |
| [inference.py](../../src/terrarium/inference.py) | Reservations, dispatch markers, settlement and admission pauses | Duplicate paid dispatch after an uncertain request |
| [persistence.py](../../src/terrarium/persistence.py) | Verified atomic world commits, bounded snapshots, cursor, replay and read-only accounting summaries | Fabricated effects, partial world updates or duplicate decision identities |
| [fixtures.py](../../src/terrarium/fixtures.py) | Scripted proposals, synthetic prices and injected failures | Test behavior becoming a hidden production policy |
| [dashboard.py](../../src/terrarium/dashboard.py) | Authenticated private controls, one worker, persisted operator status and explicit run requests | Startup triggering spending, concurrent app workers or lost operator run status |

## Trust boundaries

The provider cannot write world state. Even strict structured output is only a proposed action. Native tools expose `move` and `wait`, not a shell or arbitrary Python execution. World state changes only after runtime checks and a local transaction.

Secrets belong to the transport client. The private app reads its mounted key when hosted inference is explicitly requested; startup does not start a run. Persisted request envelopes omit authorization headers. Private records are not ready-made public exports; publication filtering remains planned.

The private ZimaOS app is installed and verified: bounded structured-output and native-tool smokes completed, and the operator confirmed history survived restart. See the [0.1 release evidence](../releases/0.1/README.md). The static public viewer remains planned.

Interview takeaway: adapters own provider differences; domain code owns physics; the ledger owns admission; storage owns committed effects. A framework or a model response does not replace those responsibilities.
