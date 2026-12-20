> Historical scope/design reference. Current priorities and authorization are defined by [PLAN.md](PLAN.md). Original status and recommendations below may be superseded.

# Open-source architecture review

Status: Proposed, awaiting approval. Reviewed 2026-12-14. This is a documentation decision, not a deployment benchmark or authorization to start implementation.

## Recommendation

Release 0.1 stays a single-agent CLI: Python 3.12, uv, Pydantic, pytest, standard-library SQLite and structured JSON logs, one scripted adapter and the OpenAI-compatible Python SDK through [OpenRouter](MODEL-STRATEGY.md). The first supervised benchmark compares Qwen3.5 9B, DeepSeek V4 Flash and GPT-6 Luna, subject to current endpoint preflight, testing structured outputs and native function calls separately. Use synthetic data, cap requests and cost, and measure billed usage in an 18-decision smoke run. No workflow server, trace server, agent framework or gateway is required.

**DBOS Transact is the preferred durable-execution candidate.** Try its MIT-licensed Python library embedded in the same single worker with file-backed SQLite in release 0.2, or sooner as a narrowly scoped spike after approval. It can replace startup recovery, workflow scheduling and completed-step bookkeeping if the tests show a net simplification. It cannot replace Terrarium's world rules, event history, turn IDs, budget ledger or external-call safety. Do not build a reusable in-house scheduler or orchestration framework as a fallback. Use the minimal single-writer runner and explicit resume until DBOS earns adoption. Unattended runs require recovery and cost gates, regardless of runtime.

## Portfolio-driven refinement

Use **LangGraph OSS** as the first deliberately showcased framework, in a small 0.2.1 observer workflow after the first replay, not as the simulator's durability engine. That gives the project a concrete example of graph orchestration, structured evidence, evaluation and human review without operating another service. The durability scores below still apply to the simulation runner. The [observer ADR](adr/005-observer-evals.md) and [roadmap](archive/2026-12-19/ROADMAP.md) define the boundary and demo. [Future](https://job-boards.greenhouse.io/future/jobs/4745515005) and [EQT](https://job-boards.greenhouse.io/eqtcorporation/jobs/5475011008?gh_src=2gpd3fg18us) were examples of postings that name agent frameworks alongside evaluation, integration or tool-use skills; they are examples, not a market survey or a promise about job eligibility.

## Independent judge: durable execution

A separate LLM reviewer assessed the candidates independently before reconciliation with this review, using the same project constraints and checking primary documentation. Ratings are 1–5: 5 direct fit, 3 viable with significant caveats, 1 mismatch. Weights: ZimaOS operations 30%, recovery primitives 30%, fit with a separate domain ledger 20%, open-source licensing 10%, transferable learning 10%. This is one LLM reviewer, not a human assessment, a cross-model consensus, or a measurement of resource use.

| Candidate | Ops | Recovery | Domain fit | OSS | Learning | Score / 100 | Decision |
|---|---:|---:|---:|---:|---:|---:|---|
| DBOS Transact + SQLite | 4 | 5 | 4 | 5 | 5 | 90 | First durability spike |
| Minimal Python + SQLite | 5 | 3 | 5 | 5 | 4 | 86 | 0.1 baseline and fallback |
| LangGraph OSS | 4 | 4 | 3 | 5 | 4 | 78 | Use in the observer; not a second simulation scheduler |
| Restate | 3 | 5 | 4 | 2 | 4 | 76 | Fallback if service-style orchestration matters and source-available terms are acceptable |
| Hatchet | 2 | 4 | 3 | 5 | 3 | 64 | Revisit only with real worker/queue needs |
| Prefect | 2 | 3 | 3 | 5 | 3 | 58 | Better fit for batch jobs than the turn loop |

The judge's strongest objection: **a workflow checkpoint is not a scientific event log, and replaying a workflow is not the same as replaying a civilization.** The runner can recover just as the inference provider accepts a request. Neither DBOS nor the alternatives can infer whether that request was billed. The practical DBOS lead is narrow: shifting 10 weight points from recovery to operations would favor the minimal runner instead. Let restart tests and operating overhead decide rather than the score alone.

### Capability and licensing checks

- **DBOS Transact Python:** [MIT core](https://github.com/dbos-inc/dbos-transact-py/blob/main/LICENSE), [embedded Python with SQLite supported](https://docs.dbos.dev/python/programming-guide), [workflow recovery](https://docs.dbos.dev/production/workflow-recovery) and [transactional datasources](https://docs.dbos.dev/python/tutorials/transaction-tutorial). A single executor can recover its work on startup without Conductor; PostgreSQL is recommended upstream for production. Pilot a pinned SQLite configuration on a single local writer, not shared NAS/network storage or multiple writers. Enterprise extensions and Conductor are not required for the pilot.
- **Restate:** [self-hostable service](https://docs.restate.dev/server), persistent journal/checkpoints and durable service invocations. Separate server plus the Python endpoint/service. The [current server license](https://github.com/restatedev/restate/blob/main/LICENSE) is BUSL 1.1, not OSI open source during the restricted period; its additional grant permits internal and own-workflow use, with version-specific change to Apache 2.0. Do not treat its private-use grant as an open-source license.
- **Hatchet:** [MIT core](https://github.com/hatchet-dev/hatchet/blob/main/LICENSE), [self-hosted control plane and workers](https://docs.hatchet.run/self-hosting), backed by PostgreSQL; RabbitMQ is optional. Durable tasks and worker coordination solve needs this single-writer simulation does not have yet.
- **Prefect:** [Apache 2.0](https://github.com/PrefectHQ/prefect), Python flows/tasks, retry policies and persisted results. [Local server](https://docs.prefect.io/v3/how-to-guides/self-hosted/server-cli) can use SQLite; a deployment with workers adds orchestration overhead, and the [full Docker example](https://docs.prefect.io/v3/how-to-guides/self-hosted/server-docker) adds PostgreSQL and Redis. Those are not mandatory for local experimentation. Good candidate for future batch benchmark/export jobs, not the primary domain turn engine.
- **LangGraph OSS:** [MIT library](https://github.com/langchain-ai/langgraph/blob/main/LICENSE), [checkpointers and stores](https://docs.langchain.com/oss/python/langgraph/persistence), [SQLite checkpoint package](https://pypi.org/project/langgraph-checkpoint-sqlite/); no paid Agent Server required for a library pilot. Good for graph-shaped agent flows, interrupts and checkpoints. Its state snapshots must not become a parallel source of world truth. Use the library for the read-only observer workflow first; do not stack it with Pydantic AI and DBOS for the same job.

## DBOS adoption gate (after approval)

Compare the pinned DBOS Python+SQLite worker against the same minimal runner, deterministic fixture and scripted provider. Use a persistent local disk and stable executor/application-version configuration; test restart and upgrades explicitly. DBOS owns workflow progress only. Keep world state, events, cursor and inference ledger in a Terrarium-owned transaction. If separate SQLite files are used for framework metadata and the domain store, assume no atomic cross-file commit; make resuming and applying a committed turn idempotent. Store only small workflow references, not prompts, credentials or unredacted provider payloads in workflow metadata.

1. Reserve the maximum approved cost and persist a stable attempt ID before any dispatch. Record a dispatch marker before sending. Disable automatic transport retries in the pilot and never send again on an ambiguous dispatch merely because the workflow restarted. Reconcile from provider evidence or conservatively retain the reservation and pause that run; operators may explicitly resolve or skip it. A crash before the marker may safely resume without starting another charged attempt.
2. Persist the result and reconcile usage before validating/applying the action. Commit the effect, event and cursor atomically with unique run/generation/turn identity. If a crash happens after commit but before the workflow recorded completion, return the committed result instead of applying it again.
3. Inject process termination before dispatch, after the request may have reached the provider, after response persistence, and after domain commit. Verify the same committed state hash, no duplicated turn effect, no auto-resend/refund of an ambiguous request, no inference during replay, and correct pause/resume. Keep confirmed wait, in-flight/failed inference and rejected action separate.
4. Record idle/peak RSS, local disk growth, restart time and unaffected NAS workload behavior on ZimaOS with the same 600-decision scripted fixture. Include SQLite backup/restore and pinned workflow-version restart in the deployment gate. Adopt only if the pinned SQLite mode supports the required recovery, introduces no additional server, and demonstrably removes custom lifecycle/operating code without a material hit to host headroom. If it fails, keep explicit single-writer resume and decide separately before introducing Postgres or unattended operation.

## Supporting tools: choose one per job

Fit is for the **early** project (1 poor, 3 optional, 5 essential), not a universal quality rating. Licenses below refer to the cited upstream component; pin and recheck package/container licenses before installation. Free self-hosting means no platform subscription for the proposed core, not zero hardware, maintenance or inference cost.

| Candidate | Fit / 5 | Capability, license and decision |
|---|---:|---|
| [Pydantic AI](https://pydantic.dev/docs/ai/production/) | 3 | [MIT](https://github.com/pydantic/pydantic-ai/blob/main/LICENSE), in-process typed model/tool handling with [DBOS integration](https://pydantic.dev/docs/ai/capabilities/durable_execution/dbos/). Keep the native adapter for 0.1; compare an interchangeable adapter later if native provider glue becomes repetitive. Pydantic validation itself is essential. |
| [Pydantic Evals](https://pydantic.dev/docs/ai/evals/evals/) | 4 | MIT package in the Pydantic AI repo; in-process datasets with deterministic and model evaluators. First optional offline eval harness once a versioned labeled dataset exists. pytest still gates invariants. No hosted telemetry or evaluator service required. |
| [DeepEval](https://github.com/confident-ai/deepeval) | 2 | [Apache 2.0](https://github.com/confident-ai/deepeval/blob/main/LICENSE.md), pytest-style and ready-made G-Eval/agent/RAG metrics. Only as an alternative to Pydantic Evals if a needed metric is easier to validate there. Review [telemetry defaults](https://deepeval.com/docs/environment-variables) before any use. |
| [Langfuse](https://langfuse.com/self-hosting/configuration/scaling) | 1 | [MIT core with separately licensed enterprise parts](https://github.com/langfuse/langfuse/blob/main/LICENSE); trace, prompt and eval UI, but self-hosting includes app/worker, PostgreSQL, ClickHouse, Redis/Valkey and blob storage. No deployment at this scale. |
| [Arize Phoenix](https://github.com/Arize-ai/phoenix) | 3 | [Server under Elastic License 2.0](https://github.com/Arize-ai/phoenix/blob/main/LICENSE), source-available rather than OSI open source. OTel trace/eval UI, single private process/container and [SQLite configuration](https://github.com/Arize-ai/phoenix/blob/main/src/phoenix/config.py) possible. Optional only if trace inspection becomes painful and terms are acceptable; redacted spans, separate store and no public service. Never alongside Langfuse here. |
| [LiteLLM](https://docs.litellm.ai/docs/) | 2 SDK / 1 proxy | [MIT core with separately licensed enterprise components](https://github.com/BerriAI/litellm/blob/main/LICENSE). In-process SDK could normalize several providers later; proxy adds a service and budget persistence/operating dependencies. No proxy or automatic provider fallback now. [Fail-closed configuration](https://docs.litellm.ai/docs/proxy/fail_closed_budgets) is not a substitute for the domain reservation ledger. |
| [sqlite-vec](https://github.com/asg017/sqlite-vec) | 2 | MIT OR Apache 2.0 native extension; pre-v1, needs target-platform load/ABI test and a pinned build. First establish an FTS5 baseline, then compare local vector/hybrid retrieval only if labeled queries show a gap. No separate vector service. |
| [NetworkX](https://github.com/networkx/networkx) | 2 | [BSD 3-Clause](https://github.com/networkx/networkx/blob/main/LICENSE.txt), in-process Python graph analysis. Cheap to add as offline analysis when influence/history questions justify it; centrality is not proof of leadership. |

## Observability and evaluation

Structured JSON and stable run/turn/attempt IDs first; record model ID, outcome, latency and usage/cost without logging credentials or hidden reasoning. Later add OpenTelemetry instrumentation when cross-component traces are useful; prefer it as an export format, not a reason to install a collector or UI on day one. Replay and the read-only observer consume domain records, not workflow or tracing databases. Start with deterministic assertions and manually labeled cases; use at most one offline judge harness for semantics, with evidence IDs, abstention and calibration against human labels. Gates such as budget, isolation and conservation remain deterministic. This architecture review used a read-only LLM critique; it did not run a provider evaluation, a ZimaOS benchmark or a simulation.

## Approval

Review the 0.1 dependency boundary, the DBOS pass/fail criteria, and the decision to defer source-available trace/workflow services by default. No application code or installation begins before the owner approves.
