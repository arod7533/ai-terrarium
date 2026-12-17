# Product and system requirements

Status: Proposed | Scope: incremental releases, not a single implementation task

## 1. Product intent

Observe autonomous LLM inhabitants over successive generations, investigate whether measurable customs, hierarchy, resource management and institutions emerge, and expose real results through a narrative-first public website. Build the project as a hands-on curriculum, emphasizing understanding over framework accumulation.

All four aims are equally important: hands-on AI engineering, credible portfolio evidence, reproducible social experiments, and low-cost local operation. The [research questions](research/RESEARCH-QUESTIONS.md) define a matched artifact-visibility study. Do not delay the first runnable demo to implement all future society mechanics; do not present synthetic validation as observed social evidence.

### Users

- Operator/researcher: configure, start, inspect, pause, extend and optionally disrupt worlds.
- Spectator: read chronicles, browse agent dialogue/actions, replay history and inspect evidence.
- Technical reviewer: examine architecture, experiments, model usage, traces, limitations and source.

### Non-goals

No claims of consciousness; no real trading, financial accounts, browser, shell, real weapons or unrestricted code execution by agents. No game engine, avatar animation, scripted social drama or mandatory cooperation. No public execution endpoint in initial releases.

## 2. Initial world and runtime

**Release boundary:** 0.1 is a single-agent, two-location CLI with a scripted 18-decision test, pure reducer, atomic local turn ledger, budget gate and one live provider smoke test after limits are verified. W01–W05 below describe the multi-agent world targeted by 0.2 and later phases, not the 0.1 build scope. See the [architecture review](ARCHITECTURE-REVIEW.md).

| ID | Requirement | Acceptance criterion |
|---|---|---|
| W01 | Three connected rooms (Commons, Alcove, Annex), six persistent movable objects, public notes. Three identical agents begin together. | Fixture loads deterministically; all objects have stable IDs and valid locations. |
| W02 | Local observations and communication; agents cannot see remote rooms or other agents' private memory. | Tests demonstrate inaccessible data cannot enter prompts or tool results. |
| W03 | One world action plus optional short utterance per turn: move, pick up, drop, give, read/write note, speak-only or wait. | Valid actions mutate state once; invalid ones produce an error event without unauthorized mutation. |
| W04 | Round-robin scheduler, 18-turn smoke test, 120 total decisions per generation (40 each for three agents). | Counts and ordering are reproducible; retries do not advance the turn. |
| W05 | Optional predetermined route closure after turn 60, before decision 61. | Identical scheduled event in paired experimental conditions; event visible locally as appropriate. |
| W06 | No goal, reward, persona, survival obligation, assigned hierarchy or automatic anti-boredom steering in baseline. | Versioned prompt and configuration contain no such instructions; wait is valid. |
| W07 | Versioned world rules, prompt templates, model configuration, seed where supported, and starting fixture. | Every run exports its configuration and version identifiers. |

## 3. Memory and generations

| ID | Requirement | Acceptance criterion |
|---|---|---|
| M01 | Recent eight observable events, plus current observation. Optional private notebook capped at 500 tokens. | Agent context is bounded; no cross-agent private data. Notebook updates use same response where practical. |
| M02 | Public physical notes have stable IDs, location, author, creation turn and revision lineage. | A later agent can retrieve an accessible note; historical revisions remain auditable. |
| M03 | Default civilization: five generations, 120 decisions each, 600 total; retire and replace all three simultaneously. | 15 distinct identities; world, objects and public artifacts persist; private memory and conversation context reset. |
| M03a | Test synchronized successor cohorts with the same physical state and a matched ancestral-artifact visibility condition. | Private memory, provider session, retrieval and context are reset and inaccessible; operator lineage remains auditable; observer is off-path. |
| M04 | Pause at configured generation/budget limit; extend without resetting history. | Resume preserves committed state and counters. |
| M05 | Later: keyword retrieval (SQLite FTS5), embeddings and hybrid RAG over authorized records only. | Search returns source IDs and respects location, ownership, generation and deletion rules. |
| M06 | Later: optional overlapping generations, persona cards, reflection/dreaming and skills. | Each separately configurable and versioned; extra calls charged to budget. |

## 4. Observation and public experience

| ID | Requirement | Acceptance criterion |
|---|---|---|
| O01 | Narration-first feed: dialogue, executed actions, world events, declared intentions if enabled. No required agent graphics. | Visitor can follow chronology and distinguish speech from actual state change. |
| O02 | Expandable turn inspector: exact permitted observation, retrieved records, proposed action, result, token usage, cost and latency. | Every displayed claim links to evidence; no claim of access to hidden chain of thought. |
| O03 | Independent read-only narrator, default every 20 turns and at generation boundaries. | Narrator cannot write world state or feed conclusions back to inhabitants; summaries cite event IDs. |
| O04 | Chronicle, artifact archive, bookmarks/tags, experiment comparisons, playback controls. | Published replay works without inference or private server connectivity. |
| O05 | Publish via existing GitHub Pages portfolio at proposed /terrarium/ route. | Static viewer renders exported JSON; public project card links to replay and source. |
| O06 | Public exports include only allowlisted synthetic content, escaped as text, no keys, host details, raw headers or private operational logs. | Tests scan exports; website handles missing/stale data and labels timestamps and run status. |

The 0.2.1 checkpoint is a read-only observer prototype over committed replay records. It uses LangGraph OSS in-process to produce typed, evidence-linked candidate findings, validates factual claims where domain records permit, and routes unsupported or uncertain findings to review. Observer output and review never change the world or enter inhabitant prompts. Record cost/latency and compare against a deterministic summary and a small labeled fixture. Export static approved report data only; a public view never calls the model. Full chronicles and narrator cadence remain 0.5.

## 5. Optional interventions and experimentation

| ID | Requirement | Acceptance criterion |
|---|---|---|
| I01 | Preconfigured natural events and explicit administrator interventions, applied only at turn boundaries. | Event source, payload, timestamp, before/after state and approval are logged. |
| I02 | Fork from a committed checkpoint with lineage and independent budget. | Parent unchanged; child starts from exact checkpoint state and records configuration differences. |
| I03 | Later: natural-language intervention proposals mapped to typed, allowlisted events requiring approval. | Free text cannot execute tools directly or expand permissions. |
| I04 | Later: public suggestions/voting, not direct execution. | Moderation, quotas and administrator approval; no anonymous inference triggers. |

## 6. Economy and social simulation (later releases)

Begin with four to five connected regions, three resource types (wood, stone, food) and bounded initial stocks. Proposed quantities and recipes must be play-tested; no claim that they induce behavior. Expand to six inhabitants per society, then two societies of six, retaining smaller baselines.

| ID | Requirement | Acceptance criterion |
|---|---|---|
| E01 | Finite regional deposits; gather, transport, store, withdraw and give resources. | Conservation tests: stock never negative; all transfers conserve quantities; extraction debits region. |
| E02 | Optional bounded regeneration and deterministic production per simulation round, independent of wall-clock speed. | Resource stock never exceeds capacity; production/consumption recorded. |
| E03 | Atomic barter and nonbinding future promises; no initial currency. | Trade checks both balances and commits both transfers or neither; promises may be broken. |
| E04 | Construction consumes actual resources and confers explicit capabilities (storage, library, farm, settlement). | Build fails without materials; completed structures persist and effects are deterministic. |
| E05 | Named groups, proposals, membership, voluntary agreements and later enforceable shared access policies. | No preassigned leadership; social claims do not automatically grant permissions. |
| E06 | Abstract territorial contests, alliances, diplomacy and peace; no detailed combat subsystem. | Typed rules resolve outcomes and update territory/resources; no real-world tools. |
| E07 | Inheritance: public property persists; retiring personal inventory deposited locally; private stores/claims follow explicit configured policies. | No resource duplication or unexplained disappearance at turnover. |
| E08 | Optional survival pressure, differing resource endowments, migration and fluid society membership. | Each independent experimental toggle; baseline unaffected. |

## 7. Agentic capabilities and security

| ID | Requirement | Acceptance criterion |
|---|---|---|
| A01 | Native provider tool calling and typed Pydantic validation. | Malformed/unauthorized requests rejected; execution result separately recorded. |
| A02 | Later Pydantic AI runtime adapter, custom MCP server/client exposing scoped tools/resources; separate read-only observer interface. | Same world semantics across adapters; caller identity bound by runtime, not model-supplied arguments. |
| A03 | Skills are versioned optional instruction bundles; not automatically loaded in baseline. | Skill use logged; allowed tools unchanged by skill text. |
| A04 | Scout request: fixed worker template, six turns from same generation budget, at most one per run initially; no recursion or new permissions. | Spawn and expiration auditable; scheduler records displaced turns; request rejected if budget insufficient. |
| A05 | Agent content including historical notes is untrusted data, not system instructions. | Adversarial note/tool tests cannot access secrets, host, network, other private memory or admin tools. |

## 8. Operational requirements

- ZimaOS Docker Compose; persistent SQLite on local disk, WAL, foreign keys, one authoritative writer. One app service by default; FastAPI/private dashboard delivered in 0.1 at the operator’s request. No direct public inbound connection. No required provider gateway, workflow server, tracing UI or vector server. Pilot [DBOS + SQLite](adr/009-durable-execution.md) before unattended operation; keep it optional until validated on target hardware.
- Commit action, state changes, scheduler cursor and event atomically under a unique run/generation/turn identity. Persist attempt, reservation and dispatch marker before external requests. If a request might have reached a provider, pause, retain the reservation, and require reconciliation or explicit resolution. Restart must not redispatch ambiguous requests or double-apply actions. Replay reads domain events and makes no model calls; never claim exactly-once external inference.
- Bounded retries, timeouts, schema errors, rate-limit handling, restart recovery, graceful shutdown, backups and restore tests. Pause on unrecoverable errors or spending limits, not silently change rules.
- Initial proposed budget $20/month, configurable per-run cap (suggest $2 for five generations) and max calls/tokens/runtime. Track observer, embedding, reflection and retry costs. Use current pinned-endpoint rates and reserve a conservative maximum billable cost before each call. Enforce per-agent token limits, civilization budget and separated role pools under the shared monthly cap. Automatically pause before an unaffordable call, or on unresolved/ambiguous billing. Record model/provider and reasoning mode, native/billable tokens, output or tool proposal, actual cost and latency. No automatic credit replenishment. Provider billing may differ; budget is a control target, not a guarantee.
- One inexpensive model decision call per turn where practical. Python handles deterministic work. The [OpenRouter adapter and model strategy](MODEL-STRATEGY.md) use the OpenAI-compatible SDK, scripted local/CI and optional Ollama later. Resolve per-civilization, per-agent, observer and evaluator profiles in the manifest. Restrict each controlled arm to one model and eligible endpoint; no silent fallback. Synthetic observations only; private ZimaOS exclusively holds the gateway key.
- Optional experiment pacing: accelerated or five–ten minutes per decision, simulated time independent of wall time. No continuous unbounded spending.
- Public publishing is outbound only; initial manual or generation-boundary JSON publication; later object storage polling. Scoped publisher credentials separate from inference secrets; no credentials in repository.
- Basic pytest, CI, structured logs and deterministic evals from first release; OpenTelemetry and formal evaluation expansion later.

## 9. Definition of first public milestone

The 0.4 static replay preview may launch without an observer when it has sanitized records. The full public milestone is a completed five-generation civilization with actual event-backed 0.5 narration, replay, configuration, cost and limitations; at least one replicated memory comparison, plus smoke and recovery tests. No need for economy, war, RAG, MCP or scouts to ship the first public milestone. Publish null results too.
