> Historical document. Superseded by [the current plan](../../PLAN.md) and [current state](../../CURRENT-STATE.md). Retained for provenance; recommendations and deployment claims below are historical.

# Phased implementation and learning plan

Each phase is a release gate, not a promise about delivery dates. Implement only the current phase, preserve previous experiment configurations, and record what was learned. Use AI assistance for explanation, review and testing rather than generating the entire project at once.

| Release | Build | Learn | Exit criterion |
|---|---|---|---|
| 0.1 (complete) | One-agent CLI, deterministic reducer, typed outputs/tools, scripted/OpenRouter adapter, minimal SQLite ledger and structured JSON logs | Model APIs, Pydantic, atomic effects, safe budget reservation | 18-decision scripted run and bounded live smoke; validated outputs, zero-inference replay, restart and cost tests |
| 0.2 | Three agents, rooms/objects, explicit scheduler, FastAPI local feed; optional gated DBOS + SQLite comparison | Multi-agent orchestration, workflow recovery vs. domain replay | 18-turn smoke and 120-turn run; [DBOS pilot](../../adr/009-durable-execution.md) decides whether it replaces explicit recovery before unattended operation |
| 0.2.1 | Small read-only LangGraph observer over a 0.2 replay | Graph state, structured findings, evidence validation, human review and evals | One reproducible report, offline eval fixture, and measured cost/latency; no effect on the simulation |
| 0.3 | Private notebook and controlled comparisons | Context engineering, memory, basic evals | Replicated memory comparison with evidence and costs |
| 0.4 (complete) | Short matched turnover pilot first; then five generations, checkpoints, pause/extend, private ZimaOS deployment, static replay preview | Lifecycle, lineage controls, durability, deployment | **Null result:** Generational mechanism works but no artifacts emerged. Mortality awareness alone doesn't create artifacts. |
| 0.5 | Extend the 0.2.1 observer into a read-only narrator, tags, chronicles and narrative portfolio release; optional offline Pydantic Evals | Structured extraction, OTel where needed, evaluator calibration | Evidence-linked summaries, noninterference and human-labeled validation |
| 0.6 | FTS5 baseline, optional gated sqlite-vec semantic/hybrid retrieval | Embeddings, scoped retrieval, grounding and evals | Introduce vectors only if measured retrieval lift justifies them on the same eligible corpus |
| 0.7 | MCP tools/resources, read-only observer interface, optional skills | MCP server/client, scoped permissions, reusable instructions | Direct/MCP parity, denied unauthorized calls |
| 0.8 | Interventions and checkpoint forks | Human-in-loop, audit, counterfactual experiments | Matched branches with recorded intervention |
| 0.9 | Six-turn scouts, optional reflection/personas | Delegation, handoffs, lifecycle and context | Bounded scout trace, independent feature toggles |
| 1.0 (current) | **Lifeboat Model:** Resources with cost/value, functional notes, uncertain mortality. Test whether material pressure creates human-like behavior around legacy and recording. | Scarcity, interdependence, material stakes, human condition analogy | Agents create artifacts when survival requires memory. Each phase gates the next. |
| 1.1 | Construction, six-agent society, institutions, customs | Persistent capability changes, social network analysis | Buildings persist; evidence-based influence and custom metrics |
| 1.2 | Two societies, diplomacy, abstract conflict, migration | Multi-society coordination, long-horizon experiments | Controlled contact and resource asymmetry experiments |
| Later | Overlapping generations, advanced governance, public voting, optional alternate runtimes | Succession, security, comparative orchestration | Separate experiments; no direct public execution |

The [research protocol](../../research/RESEARCH-QUESTIONS.md) follows the first executable demo rather than delaying it. Refer to [component reuse](../../research/COMPONENT-REUSE.md) before adding dependencies and preserve the four [learning, portfolio, research and cost gates](../../research/DIFFERENTIATION.md). No optional DBOS, RAG, MCP, economy or extra UI service is required to start 0.1.

0.1 closed on December 16, 2026; see the [release evidence](../../releases/0.1/README.md). The private ZimaOS control app was brought forward at the operator’s request. This changes deployment scope, not the single-agent simulation boundary.

## Potential publication avenue

Keep **The Inhabotants** as a lightweight public outlet for Terrarium's actual histories. First prove worthwhile simulation output, then faithful automated publication and returning niche readers. A shared website and branded updates can support optional contributions to continue the experiment. Paid disruptions and paid audience influence are outside the initial plan. Social payouts are speculative; use reader interests and measured operating effort to inform future revenue models. The $10–20k annual operating-profit aspiration remains longer-term, not an initial success criterion.

Develop reusable skills, deterministic checks and bounded automation so agents do most routine work. Future scope includes approved account setup and scheduled posting where supported, with human verification as an explicit exception. Start with one primary social channel; expand only if low-maintenance cross-posting is demonstrated. No account creation or external publication is authorized by this plan. Weak audience results may defer this avenue without invalidating Terrarium. See the [requirements and viability gates](../../REQUIREMENTS.md#potential-public-avenue-the-inhabotants).

## 0.2 implementation sequence

1. **Shared-world foundation (implemented):** three agents, neutral Room A/B/C with explicit connections, six objects, local observations, fixed round-robin turns and ownership-checked move/pick-up/drop/give/wait actions. `shared_world.py` and its tests are isolated from the released 0.1 runtime so old histories keep their rules.
2. **Durable multi-agent decisions (implemented, offline-tested):** versioned run schema, atomic world/cursor commits, per-agent feedback, replay and process-crash recovery. Reuse existing billing admission and response settlement; do not hold a database transaction across inference. A resolved invalid action consumes one scheduled decision; transport uncertainty pauses before committing a turn.
3. **Communication and artifacts (implemented, offline-tested):** scoped messages and public notes with authorship and source event IDs. Distinguish speech and claims from executed transfers. Do not add story-generation machinery to the world reducer.
4. **Provider/context integration and baseline measurements (implemented, mocked HTTP):** explicit 0.2 action schemas and profiles, observation isolation, action/outcome counts, calls, spend and latency. Old 0.1 manifests must not silently adopt new tools or context.
5. **Release verification:** inspectable 18-turn scripted interaction/recovery artifact, then separately authorized 18-turn live smoke and bounded 120-turn run. Evaluate DBOS against the explicit recovery implementation before adopting it for unattended work. No live 0.2 support is claimed by the offline foundation.

The immediate milestone is durable shared-state execution, not social publishing. The 0.2.1 read-only observer can later assess whether records contain material worth following, without influencing inhabitants.

## Each release must stand on its own

Pick **one thing worth watching and one engineering claim worth proving** before writing code. Each release leaves behind a self-contained, inspectable artifact: a replay or test fixture, the command to reproduce it, one deliberate failure, what we measured, and what the outcome does not establish. A short terminal demo and plain JSON are legitimate deliverables; a dashboard or a long civilization run is never required just to make an early milestone shareable. A null result is still an interesting release if the question and test are clear.

| Release | One question worth watching | Standalone artifact |
|---|---|---|
| 0.1 | What happens when a model proposes a move the world does not allow? | Terminal replay with a legal move, deliberate wait and rejected move; prove the rejected move leaves world state unchanged. Scripted first; short paid smoke after the cost gate. |
| 0.2 | With no assigned roles or goals, do three agents coordinate in a shared room or mostly do their own thing? | Short, inspectable shared-room replay with a handoff or an uneventful stretch, annotated with executed actions rather than a fabricated story. |
| 0.2.1 | Can the observer tell a promised handoff from an actual transfer? | One evidence-linked LangGraph report with a true event, a false claim, and an ambiguous case routed to review. |
| 0.3 | Does a private notebook change what agents actually do after earlier events scroll out of context? | Matched memory-on/off replays and a few event-based measures, including failures and cost. |
| 0.4 | What survives when new agents inherit the room but not the founders' memories? | Short paired turnover replay first; expand to the full study only once the contrast is measurable. |
| 0.5 | Can an outsider understand the history and independently verify the narrator's claims? | Static public chronicle that takes a reader from a claim to the supporting events without access to ZimaOS. |
| Later | Choose one question before opening the phase, such as whether keyword or semantic search recovers the right artifact, or whether residents follow an unassigned storage rule when space is scarce. | One scoped comparison or demonstration with controls and evidence. Don't start a phase just to install a tool. |

Use the scripted adapter for proof and replay at no inference cost. The 0.1 minimum gate uses an 18-decision scripted run and short bounded live compatibility smokes. Measure an 18-turn live smoke before funding longer comparisons, and favor a few matched runs over a single long run. The first live batch can be scoped within a proposed $5 allowance under the existing $20 monthly plan; this is a planning recommendation, not permission to spend. Stop a phase when its demo and teach-back are useful, even if the next feature is tempting.

## Engineering workflow

For each release: write a small ADR if a decision changes; implement deterministic tests before live inference; run a short smoke test; inspect exact prompts, tool calls and outcomes; record cost and failure cases; publish a release note and one reproducible experiment where applicable. Use versioned fixtures and fake model responses in CI. Do not require live paid APIs in CI.

## Learning and proof gate for every milestone

Use concept-led engineering checkpoints. The assistant implements routine code; Tony focuses on consequential design decisions, alternatives, failure modes and interpreting evidence. Writing small functions is not the learning gate.

For each checkpoint, explain the problem and conventional pattern, compare alternatives, demonstrate a realistic failure, measure the relevant outcome, and state what remains unproven. Capture an interview-ready explanation grounded in actual project evidence, not just terminology.

Cover these areas as the implementation makes them testable:

- Context engineering: explicit observations, prompt structure, token budgets, isolation and untrusted content.
- Memory: storage versus exposure, bounded recent history, private notebooks, stale records and generation reset.
- RAG: authorized corpus, chunking, indexing, keyword/semantic retrieval, relevance and separate retrieval/answer evals. Add vectors only after a measured baseline.
- Agent loops and tools: typed actions, feedback, stopping conditions, authorization and bounded retries.
- Tests and evals: deterministic invariants versus probabilistic behavior, fixtures, labeled datasets, baselines and judge calibration.
- Measurement: cost, latency, reliability, denominators, repeated trials and fair comparisons.
- Logging and tracing: run/decision/attempt identity, exact permitted context, proposals, execution outcomes and usage; keep secrets and hidden reasoning out.
- Reliability and security: atomic commits, idempotency, ambiguous inference dispatch, prompt injection and spending limits.

Each evidence note records: **Decision / alternatives / demonstrated failure / measurements / limitations / interview explanation.** Scripted fixtures prove execution behavior, not model competence. A legal wait is not a failure in a baseline with no assigned goal.

## Proposed repository layout (create as needed)

```text
terrarium/
  pyproject.toml
  src/terrarium/
    world/          # rules, state, events, resources
    agents/         # context, lifecycle, runtime adapters
    tools/          # schemas, handlers, authorization
    providers/      # model gateway and budgets
    persistence/    # SQLite, migrations, checkpoints
    memory/         # notebooks, retrieval
    observer/       # narrative and tags
    evaluation/     # deterministic metrics, judges
    api/            # private endpoints
    mcp/            # later protocol adapter
    publication/    # public projection/export
  viewer/           # static reusable HTML/CSS/JS
  experiments/      # versioned YAML or JSON configs
  worlds/           # deterministic fixtures
  tests/
  docs/
  compose.yaml
  .env.example      # placeholders only
  .github/workflows/
```

## Suggested first coding session

After architecture approval, begin with Python/uv/pytest, move/wait, and the scripted 18-turn single-agent loop. Add minimal local persistence and spending controls before live calls; try structured output and native tool calls separately. Develop keyless, then use the approved private ZimaOS runner with the [OpenRouter model-selection smoke](../../MODEL-STRATEGY.md) if approval/access are in place. Keep the first demo scripted and independent of hosting. The [architecture review](../../ARCHITECTURE-REVIEW.md) separates required dependencies from optional tooling, with one tool per job. The operator subsequently authorized a private dashboard and ZimaOS deployment during 0.1; those are delivered. RAG, MCP, economy and additional orchestration services remain outside this release.

## 0.2.1 portfolio and learning checkpoint

After 0.2 can export a replay, Tony builds a small LangGraph OSS workflow in the existing Python environment: **read event slice → propose typed findings with event IDs → check evidence → publish or pause for review**. Review is an optional operator action in the observer only, never a blocker for civilian turns. Use a scripted adapter to test graph routes, then one bounded provider for actual measurement. Run on demand or offline, not per turn; use the existing inference ledger, no hosted LangSmith dependency and no extra server.

Compare with a deterministic event summary and a small human-labeled set. Include a handoff claim with no transfer, a genuine transfer, and an ambiguous record (expected: abstain or review). Flag factual claims that deterministic records contradict; route unsupported or semantic claims to review rather than treating a real event ID as proof. Record unsupported-claim rate, valid evidence coverage, review/abstention rate, latency and actual billed cost with counts and denominators. Keep the fixture clearly labeled and show a measured live report separately. A demo should show one failure, how evidence or review catches it, and what improved or did not. Do not claim production or adoption from a personal project.

## Portfolio delivery

First public release before advanced social mechanics. Use **Terrarium: An AI Society Simulator** as the display title with the existing proposed portfolio route. Add a project card to the existing portfolio only after real results exist. A 90-second demo: premise (10s), early behavior (15s), evidence of a convention or inactivity (15s), world change (15s), comparison (20s), trace/cost/source (15s). Use real data and disclose edited playback speed. Future résumé claims must reflect implemented features only.
