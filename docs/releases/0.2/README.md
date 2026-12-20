# 0.2 candidate: three agents sharing one world

Candidate version: `0.2.0rc1`. Implementation, offline verification and supervised live 18/120-decision runs are available. The latest live run completed after explicit resume at the two-minute boundary. **Final closeout remains pending**, including target verification of the revised inspector; see the live evidence below. No multi-agent social result is claimed. Explicit operator resume remains the operating model; ADR 009's target DBOS comparison is still pending before unattended operation.

## What changed

Three identical agents begin in Room A with six movable objects. The connected rooms are A ↔ B ↔ C. Actions are move, wait, pick_up, drop, give, speak, read_note and write_note. There are no assigned goals, personas, rewards or activity incentives. Speech is a separate action. Notes attach to physical objects; their last writer and revision are recorded, with older revisions preserved in history.

The round-robin actor comes from the committed cursor. Each agent sees only its room, exits, co-located residents, floor objects, own inventory, own last result and last eight witnessed events. The current state retains the union of those per-agent windows, at most 24 for three residents. Unseen remote events cannot erase local history. Other inventories, remote positions and the complete operator ledger stay out of context. A locally witnessed claim is not proof of the claimed transfer.

The existing budget ledger, response persistence and world transaction are reused. At commit, actor, context and effect are independently validated. Rejected/malformed proposals preserve physics but advance the scheduler once; uncertain dispatch cannot advance a turn and is not automatically resent. Old `rooms-v1` profiles remain unchanged; `shared-v1` uses separate provider/context schemas. Replay is read-only and does not invoke models or reducers.

An optional pinned intervention closes the B–C route after decision 60, before decision 61. It is disabled by default, not an automatic drama generator. Closure cannot be requested by inhabitants or public readers.

## Inspectable offline evidence

[scripted-18.jsonl](scripted-18.jsonl) contains a complete synthetic run through the real persisted inference/world loop. It began with four decisions, resumed in another process, matched read-only replay, and tolerated repeated completed resume without additional calls. Its 18 decisions comprise:

- 2 pickups, 1 give, 1 drop and 5 moves;
- 2 utterances, 1 note write and 1 read;
- 2 waits, 2 world rejections and 1 malformed proposal.

The scheduled agents each act six times. Fifteen of 18 proposals execute, 17/18 pass schema validation. These are deliberate fixture proportions, **not measured model quality**. The ledger records 540 synthetic microdollars, 18 fixture invocations, no real model calls, no unresolved attempts and no remaining reservations. Fixture tokens use synthetic usage fields; real prompt/completion-token metrics correctly report no samples. Latency in this artifact measures local fixture execution.

[scripted-120-summary.json](scripted-120-summary.json) records a 120-decision offline run with closure enabled, 3,600 synthetic microdollars, no unresolved attempts or remaining holds. After the first 18 demonstrated actions, the fixture waits: this is a scheduler/recovery/budget check, not a long behavioral experiment. Current-state event retention stays bounded. Tests separately prove that closure rejects an actual B–C move.

153 tests pass as of December 17, 2026; independent review found and corrected observed-event retention, with no remaining blocker. Automated tests cover actual process death around preparation, uncertain dispatch, settlement and world commit; owned/local note access; attributed revision; claim versus transfer; forged actor/effect refusal; local speech visibility; preserved isolated memory; budget pauses; read-only replay; SDK requests and responses in both modes; and dashboard pause/resume/restart including a 120-decision fixture run. Existing 0.1 tests remain applicable. Hosted tests replace only HTTP with synthetic responses; they do not prove the selected live route supports these expanded schemas reliably.

## Run locally without credentials

Use a fresh database/run ID. Synthetic accounting periods are explicit labels; these commands send no network requests.

```sh
uv sync --locked
uv run pytest -q
PYTHONPATH=src uv run python -m terrarium run --db /tmp/terrarium-02.sqlite --run-id shared-demo --provider shared --month 2026-12 --steps 4
PYTHONPATH=src uv run python -m terrarium resume --db /tmp/terrarium-02.sqlite --run-id shared-demo
PYTHONPATH=src uv run python -m terrarium replay --db /tmp/terrarium-02.sqlite --run-id shared-demo
PYTHONPATH=src uv run python -m terrarium run --db /tmp/terrarium-02.sqlite --run-id shared-long --provider shared --month 2026-12 --decisions 120 --steps 120 --close-route
```

`--steps` means new decisions in this invocation. Completed resume does nothing. A duplicate creation fails rather than replacing history. Both original and shared fixture CLIs are separate from real model execution.

## Published candidate

Source commit: `e4a083718b3168f233ed3be24ac7c2dd1331e35d`. GitHub workflow [50077802223](https://github.com/arod7533/ai-terrarium/actions/runs/50077802223) passed all 153 tests, actual Linux container build, offline readiness, shared-world run/replay equality and HTTP startup checks. No real key or paid inference was used in CI.

```text
ghcr.io/arod7533/ai-terrarium@sha256:8cdda6d2bada3477f03af3d4972acee6113afc84410846f862ac50ddb3d08cb1
```

## Target and live qualification

Install the candidate digest through the existing ZimaOS app settings, preserving data/key mounts and ports. Do not restore a source checkout or build tools on the server. Startup never begins a run. Keep the original mounted key and provider key limit.

1. Select **0.2 · three agents**, offline fixture, 18 decisions. Inspect the actual give and note read, then restart and confirm history survives.
2. For the first live contract check, select the same world, OpenRouter, 18 decisions, a bounded allowance and a currently preflight-qualified exact model/route. Use native tools with 256 maximum output tokens initially; keep route closure off. This requires explicit operator payment authorization in the UI. Catalog and privacy policy must still qualify; do not silently loosen them.
3. Inspect executed actions versus claims, exact context, routing, token/latency sample counts, billed attempts and failures. A pause or invalid output is evidence to inspect, not something to hide with corrective calls.
4. Only after reviewing that smoke, separately authorize a bounded 120-decision live run. The two-minute invocation allowance can pause a longer run; resume explicitly within its original month and total cap. No auto-resume or increased spending allowance is implied.

The inspector's metrics use **committed decisions** as their denominator, count waits as valid actions, separate schema failures and world rejections, and report per-agent outcomes, transfers, utterances and note activity. Token totals include reporting counts; latency uses sample count, mean and nearest-rank p95. Run-attempt accounting separately includes billed work without committed decisions. Neither validity nor activity proves cooperation, useful memory or interesting stories.

## Publication and operational boundaries

The Inhabotants remains a potential low-maintenance public outlet for real results, not an objective in inhabitants' prompts. No public site, social accounts, posting automation, monetization or paid disruptions are implemented in 0.2. Observer assessment belongs to 0.2.1. If histories are uneventful, preserve that result rather than invent a storyline.

Known limits: no private notebooks, retrieval, generations, finite resources or autonomous reconciliation of uncertain billing. SQLite is a local single-writer ledger; these process-crash tests do not prove NAS power-loss, backup restoration or unattended operation. The Starlette/httpx TestClient deprecation warning remains nonblocking.


## Follow-up native contract candidate

The initial live shared-world run failed contract qualification: six valid waits and nine malformed outputs in 15 decisions. [Checkpoint 10](../../checkpoints/010-shared-native-contract.md) records the evidence, explicit native argument guidance under a new profile version, direct read-only inspection and pending fresh live test. Version `0.2.0rc2` is the follow-up candidate; the original rc1 image above is retained as historical deployment evidence, not the recommended next qualification image.


## Supervised live evidence — December 18, 2026

[Machine-readable summaries](live-evidence.json) were retrieved directly through restricted inspection, not transcribed from screenshots. The three 18-decision samples differ as follows:

| Condition | Outcomes | Ledger cost |
|---|---|---|
| Original baseline (`09d52210`) | 18 waits | $0.001940 |
| Balanced baseline (`c2ef9202`) | 16 moves, 2 waits | $0.001792 |
| Exploration (`7d64d5b5`) | 8 moves, 10 utterances | $0.001961 |

All three completed without invalid outputs, unresolved attempts or retained reservations. Each resident acted six times. These are single-run observations, not independent-turn replications or evidence that curiosity alone causes activity. The balanced baseline and exploration share tool formatting; the original baseline does not. The exploration transcript includes repeated introductions and an unsupported “welcome back” claim; attributed speech is not treated as authoritative world history.

The 120-decision exploration run `43cb67a2-57d5-4ce4-8984-b73f85fcccd1` used the same qualified model/route, native tools, 256 maximum output tokens, $0.10 total cap and route closure disabled. It paused after decision 103 for the two-minute invocation limit. The operator explicitly resumed the same run, which completed at 120 with 120 settled attempts, 0 unresolved attempts and 0 reservations. Each resident acted 40 times. Outcomes: 85 moves, 32 utterances, 2 waits and 1 rejected read_note because object_1 had no note. No objects were picked up, dropped or transferred; no notes were written or successfully read. All objects remained in Room A. Do not describe this as live object/knowledge exchange.

Recorded cost: 13,365 microdollars ($0.013365). Reported usage: 172,493 prompt tokens and 1,846 completion tokens. Mean latency: 1,089.79 ms; nearest-rank p95: 2,690.25 ms over 120 samples. Schema validity: 120/120; executed actions: 119/120, counting waits as valid. This verifies bounded live scheduling, speech/movement execution, rejection handling and explicit continuation across the session boundary. It does not establish emergent cooperation, useful long-term memory, civilization behavior or unattended durability. Historical failure runs remain preserved.

## Compact inspector candidate

History is server-paged (8 visible rows) and searchable by ID, status or configuration text; the legacy inspection client's default status response remains compatible. The inspector shows progress, recorded cost, invalid/rejected counts and unresolved attempts, then 15 decisions per page with agent/outcome filters. One decision panel opens at a time, with context, returned output and the full record available in collapsed disclosures. Starting a new run and raw run metadata are also collapsed. Mobile layout stacks the panes. Selection guards prevent a delayed response from another or older request replacing the current view. Paid authorization clears after successful submission.

Verification: 164 Python tests plus five Node inspector behavior tests pass. The latter execute the actual JavaScript with a minimal DOM boundary and cover pagination/filtering, inert text delayed selection responses resume target consistency and slow polling; they are not rendered-browser or visual tests. Browser access was unavailable, so final target visual verification remains an operator step. No inference policy, saved run specification or world behavior changed in the inspector update.


### Published compact inspector image

Source commit `6f2c50c331d67928431ffd377c1727ab910d7275`; [workflow 50314485597](https://github.com/arod7533/ai-terrarium/actions/runs/50314485597) passed 164 Python tests, five Node inspector tests, actual Linux container checks and publication.

```text
ghcr.io/arod7533/ai-terrarium@sha256:b9e30556224745d38bfc0a3ca6102426bf0a56fc6aed0417a6c413ff52672e94
```

This is the latest candidate image for operator installation. Keep existing mounts/ports; no new paid run is required to inspect the completed120 history. Target installation and rendered layout verification are not yet confirmed.

## Closeout reinspection

See [December 18 closeout review](closeout.md) for fresh restricted target inspection and passing local checks. Supervised execution criteria pass; exact compact image identity and rendered UI verification remain pending. See the [bounded persistence proposal](../../archive/2026-12-19/experiments-persistent-behavior-proposal.md) before further behavioral work.

Operator subsequently confirmed the compact image digest and provided desktop rendering evidence. The supervised 0.2 scope is closed with residual interactive/mobile UI coverage limits; see the closeout review addendum. Private continuity is a separate opt-in follow-up, not behavioral evidence for 0.2.
