# Phased implementation and learning plan

Each phase is a release gate, not a promise about delivery dates. Implement only the current phase, preserve previous experiment configurations, and record what was learned. Use AI assistance for explanation, review and testing rather than generating the entire project at once.

| Release | Build | Learn | Exit criterion |
|---|---|---|---|
| 0.1 | One agent, typed tools, provider adapter, fake provider | Inference, structured output, tool execution, Pydantic | Agent can act/wait; malformed actions rejected; usage logged |
| 0.2 | Three agents, rooms/objects, scheduler, SQLite, local feed | Orchestration, state, event sourcing, streaming | 18-turn smoke and 120-turn real run; deterministic replay |
| 0.3 | Private notebook and controlled comparisons | Context engineering, memory, basic evals | Replicated memory comparison with evidence and costs |
| 0.4 | Five generations, checkpoints, pause/extend, public replay | Lifecycle, durability, deployment | 600 decisions, 15 identities, artifacts persist; publish static replay |
| 0.5 | Independent narrator, tags, chronicles, experiment UI | Structured extraction, evaluator calibration | Evidence-linked summaries; observer cannot steer agents |
| 0.6 | FTS5 then semantic/hybrid RAG | Embeddings, retrieval, grounding and evals | Compare retrieval methods over same eligible corpus |
| 0.7 | MCP tools/resources, read-only observer interface, optional skills | MCP server/client, scoped permissions, reusable instructions | Direct/MCP parity, denied unauthorized calls |
| 0.8 | Interventions and checkpoint forks | Human-in-loop, audit, counterfactual experiments | Matched branches with recorded intervention |
| 0.9 | Six-turn scouts, optional reflection/personas | Delegation, handoffs, lifecycle and context | Bounded scout trace, independent feature toggles |
| 1.0 | Regions, finite wood/stone/food, storage and barter | Multi-agent economics, tool design and invariants | Resource conservation and atomic exchange; scarcity comparison |
| 1.1 | Construction, six-agent society, institutions, customs | Persistent capability changes, social network analysis | Buildings persist; evidence-based influence and custom metrics |
| 1.2 | Two societies, diplomacy, abstract conflict, migration | Multi-society coordination, long-horizon experiments | Controlled contact and resource asymmetry experiments |
| Later | Overlapping generations, advanced governance, public voting, optional alternate runtimes | Succession, security, comparative orchestration | Separate experiments; no direct public execution |

## Engineering workflow

For each release: write a small ADR if a decision changes; implement deterministic tests before live inference; run a short smoke test; inspect exact prompts, tool calls and outcomes; record cost and failure cases; publish a release note and one reproducible experiment where applicable. Use versioned fixtures and fake model responses in CI. Do not require live paid APIs in CI.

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

Create Python project and tests; define world state and a typed action union; implement move/wait and fake provider; add one native model adapter with a small budget; run a scripted fixture then a real 18-turn smoke test when multi-agent scheduling exists. Do not implement RAG, MCP, economy or UI animation in that session.

## Portfolio delivery

First public release before advanced social mechanics. Add a project card to the existing portfolio only after real results exist. A 90-second demo: premise (10s), early behavior (15s), evidence of a convention or inactivity (15s), world change (15s), comparison (20s), trace/cost/source (15s). Use real data and disclose edited playback speed. Future résumé claims must reflect implemented features only.
