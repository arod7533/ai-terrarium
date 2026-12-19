# Checkpoint 1: execution correctness is not agent competence

## Decisions

The simulation owns the schedule and world rules. A decision supplies a typed action; a pure transition function resolves it. The first runner uses scripted proposals, not a model, and stops after 18 decisions. Each proposal resolves once; no correction retries or extra acknowledgment calls occur. This keeps the execution path inspectable before paid inference is introduced.

Context is built through an explicit allowlist: instructions, the current local observation, action schema and previous outcome. The script does not consume this context; a future provider adapter will. Logging the context now establishes what we intend to expose, not evidence that a model used it. Full history and arbitrary operator state never enter the context builder.

There is no persistent memory or RAG yet. The previous outcome is short-lived working context. Later, stored memories and notes will need authorization, selection and context assembly. Retrieval quality must be measured separately from whether the model uses retrieved evidence correctly; a vector database alone establishes neither.

## Failure demonstration and measurement

Run `PYTHONPATH=src uv run python -m terrarium`.

The fixture repeats six proposals three times. It yields 6 moves, 6 waits, 3 illegal destinations and 3 missing destinations. An unknown destination passes schema validation but fails world validation. A missing destination fails schema validation before world execution. Both preserve state; waiting also preserves state but is a successful action. The tests check feedback continuity and unchanged state on failures.

Those counts have a denominator of 18 scripted decisions. They are fixture coverage, not an agent success rate. There is no assigned objective, so movement is not inherently better than waiting. A future eval needs a defined question, eligible cases and a baseline before reporting model quality. Task-specific evaluations may assign goals in separate fixtures without changing the simulation baseline.

## Observability and limitations

Each JSONL record includes schema version, run/decision/agent IDs, permitted context, raw scripted proposal, outcome and before/after state. This separates what was proposed from what executed and makes failures explainable. Scripted model calls and inference cost are explicitly zero. Timing and token usage are not measured yet; paid adapters must record actual usage and latency rather than invent values.

JSONL stdout is diagnostic output, not a durable ledger. This checkpoint does not prove restart recovery, replay, budget enforcement, provider protocol handling, private-memory isolation or prompt-injection resistance. A crash loses process state. SQLite transactions, inference attempt identities and spending admission are subsequent prerequisites for live calls. Future raw model payloads need redaction and a separate public-export allowlist.

## Interview explanation

“I separated model proposal validation from domain execution. A schema-valid action can still violate world rules, while a legal action can be unhelpful under a particular task. Deterministic tests establish execution invariants; evals need a separately defined behavioral criterion. I log context, proposals and outcomes with correlation IDs so I can locate which boundary failed. The first evidence is scripted, so I do not present it as model capability.”
