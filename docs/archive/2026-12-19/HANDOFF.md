> Historical document. Superseded by [the current plan](../../PLAN.md) and [current state](../../CURRENT-STATE.md). Retained for provenance; recommendations and deployment claims below are historical.

# Terrarium handoff — December 19, 2026

## Read first

**Read `docs/CURRENT-STATE.md` for the current project status.** This file provides historical context and operational details.

Then read:
- `docs/ROADMAP.md` — High-level phases and exit criteria
- `docs/REQUIREMENTS.md` — Product and system requirements
- `docs/research/RESEARCH-QUESTIONS.md` — Primary research question

Verify `git status`, recent commits and target run status before changing anything. Do not rely on chat history or assume that a candidate image has been installed. Latest published image: `ghcr.io/arod7533/ai-terrarium@sha256:d65c09d06a9b3913a98caa56fbede2a5ab6d3e1e359587ca9e48412764e79d49`, source commit `7749648ff51f8b04be99b877fdf49f08717dc588`. CI passed; see the release guide.

## Current objective and boundary

0.1 is closed. 0.2's implementation and supervised live 18/120-decision checks are complete; final closeout remains pending target verification of the compact inspector and review of release criteria. Do not claim unattended readiness or that all model tools have live coverage. The optional DBOS target comparison (ADR 009) is not performed; it remains a gate before unattended multi-generation operation. No DBOS dependency/service was added.

The operator requested finishing the 120-turn run before moving to a new chat. It is now completed and inspected. This change also replaces an unwieldy history/JSON inspector with server-paged searchable history, summary cards, filtered/paged decisions and one detail panel. The final UI image still needs operator installation/visual verification; browser automation was unavailable. Do not say the UI has been visually tested.

## Verified live evidence

Use `docs/releases/0.2/live-evidence.json` for complete summaries/specs. All costs are app ledger microdollars rounded upward, not a provider-invoice audit. Run UUIDs:

- Original shared native failed smoke: `2246e796-fda3-411d-bbaa-3568daadfcd4`, operator-paused at15:6waits/9invalid,1,880micro. Historical evidence; do not resume under new profiles or repair outputs.
- Corrected original baseline6: `8ba35bc7-d25c-4cc4-9c3d-1cb8aa7727d9`,6waits,557micro.
- Original baseline18: `09d52210-c418-4040-98cf-2a01438c6d1a`,18waits,1,940micro.
- Exploration18: `7d64d5b5-19df-4e98-96d3-a0005255bd25`,8moves/10utterances,1,961micro.
- Balanced baseline18: `c2ef9202-c09b-48fe-83b2-802a773fcae1`,16moves/2waits,1,792micro.
- Exploration120: `43cb67a2-57d5-4ce4-8984-b73f85fcccd1`,85moves/32utterances/2waits/1rejected read of empty note,13,365micro. Paused normally at103 for120-second invocation cap, explicitly resumed by operator and completed120. Forty turns per resident,0invalid,0unresolved,0reservations. No objects manipulated/transferred and no notes written/read successfully. Route closure off.

These are one-run exploratory observations per configuration, not causal estimates. Baseline-balanced and exploration share tool formatting but differ in instructions; the historical original prompt does not share that formatting. Activity is not cooperation. Character speech includes repeated introductions and unsupported details; speech does not establish world facts. Do not invent storylines or characterize these trials as a civilization emerging.

## Runtime design

- `shared_world.py`: immutable residents, exclusive object position, scoped speech, object-attached authored/revisioned notes, per-agent feedback and union of last8 witnessed events per resident (max24 events for3). Actor comes from cursor. No private notebook/RAG yet.
- `conditions.py`: original baseline preserved elsewhere; explicit balanced and exploration context variants. Exploration assigns broad curiosity, not specific actions/cooperation.
- `domain.py`: dispatches saved rules/context version to state type and resolver. Old rooms-v1 behavior stays unchanged.
- `provider_loop.py`: same prepare/reserve/dispatch/persist/settle/resolve/atomic-commit loop for both worlds.
- `persistence.py`: authoritative actor/context/effect validation; world state and cursor commit together; replay opens read-only and invokes no model/reducer.
- `inference.py`: existing single-worker billing ledger, no automatic retries on uncertain dispatch, persisted received evidence before normalization, synthetic/hosted budgets separated.
- `providers/openrouter.py`: SDK no retries, exact preflight-qualified route/privacy/rate card. Separate structured/native contracts and pinned prompt-treatment identities; old histories never silently change profiles.
- `dashboard.py`: private FastAPI app, one worker, process lock, no inference on restart. /status now supports limit/offset/q with additive metadata; default100 preserves read client compatibility. UI search can reach runs older than100.
- `diagnostics.py`: descriptive flags only; malformed envelopes must remain inspectable. No proposal repair.

Provider/world tests simulate transport only. Fixtures are explicitly synthetic and live paths never choose scripted behavior. The120fixture waits after its first18 demonstration decisions; it is not social evidence.

## Operation / access

Normal operation is through the ZimaOS app UI at `http://zimaos.local:8787`; keep all mounts/ports. Container `terrarium`, `/DATA/AppData/terrarium` mounted at `/data`, secret key separately mounted read-only. Temporary source checkout/build containers on ZimaOS were removed. Do not reintroduce them or use broad Docker cleanup.

Direct inspection from this checkout:

```sh
python3 scripts/inspect_terrarium.py latest --known-hosts /tmp/terrarium-known-hosts
python3 scripts/inspect_terrarium.py 43cb67a2-57d5-4ce4-8984-b73f85fcccd1 --known-hosts /tmp/terrarium-known-hosts --json
```

The SSH key is at `~/.ssh/terrarium_inspect`, user `arod7533`, host `zimaos.local`. Key access is restricted to `status` and validated `run UUID` GETs via a forced `/bin/sh /DATA/.config/terrarium/inspect` helper; it cannot deploy, run shell/Docker commands, start/pause/resume inference or reveal credentials. Never remove restrictions or bypass them. No password/key content belongs in chat/docs. Known-hosts path is temporary; if missing, establish trusted host identity through normal verification, not disabled checking. Sandbox network may require escalation. Respect async exec session completion before reading redirected JSON.

An earlier OpenRouter key was pasted in chat and replaced; do not retrieve/reuse it. Installed token and provider key stay on the server. Paid tests require explicit operator authorization and bounded settings. The current completed120 experiment does not authorize more spending.

## Working preferences

Tony wants concept-led learning: explain intent, alternatives, evals vs tests, context/memory/RAG, measurement, logging and failure modes. Implement routine work; do not assign trivial coding exercises. Prefer conventional patterns and a small system. Avoid hallucinated continuity and architecture sprawl from a prior narrative-game project. Architecture docs should be concrete and linear.

The experiment remains primary. The Inhabotants is a possible free public outlet for authentic histories with branded updates and optional support; no paid disruptions initially. Let real output, retention and low maintenance inform revenue choices. Long-term aspiration is$10–20k annual operating profit if mostly hands-off, not a launch forecast. Agents/skills should do routine work; deterministic code handles checks. No social account creation/posting is currently authorized or implemented. Do not turn baseline prompts into engagement optimization.

The user previously explicitly requested independent agent reviews. Existing reviewer task was `/root/independent_review`; if that agent is unavailable in a fresh session, follow the applicable current delegation instructions.

## Verification and next work

164 Python tests and5 Node inspector logic tests pass. Run `UV_CACHE_DIR=/tmp/terrarium-uv-cache uv run --locked pytest -q`, `node --test tests/web-inspector.test.cjs`, and `node --check src/terrarium/web/app.js` when appropriate. Known nonblocking Starlette TestClient/httpx deprecation warning. Node tests use a minimal DOM boundary, not rendered visual tests. No new dependencies.

Independent review identified/fixed lost local observation retention, malformed-output diagnostic crashes, resume selection mismatch and overlapping polling starvation. Preserve those regressions.

Next: verify the published compact inspector image is installed; inspect completed run persistence after that restart; review and explicitly close0.2's supervised scope with documented limitations. Then propose the small0.2.1 read-only observer/evidence assessment before notebook/RAG work. Do not start a new paid batch or implement automatic story/social publication just because they appear in the roadmap.

## Fresh continuation review

See `docs/releases/0.2/closeout.md`: restricted target reinspection confirms idle app and completed120 evidence; local 164 Python/five Node checks pass. Status pagination metadata is present, but the restricted interface cannot establish image digest or rendered layout. Those target gates remain pending; do not declare full closeout. `docs/experiments-persistent-behavior-proposal.md` proposes a goal-directed note-to-handoff diagnostic after offline evidence assessment. No new inference, deployment or publication was started.

## Private continuity accepted direction

Operator confirmed the compact image digest and supplied a screenshot showing deployed desktop inspector and matching completed120 summary. This establishes desktop rendering, not interaction/mobile coverage. Supervised 0.2 scope can close with those residual UI limits recorded.

User selected private continuity as the next direction. Offline foundation implemented under `shared-continuity-v1`; see checkpoint 012. It is deliberately unavailable in hosted controls pending contract qualification. No paid inference authorized. Earlier goal-directed note-to-handoff proposal is deferred: the aim is minimal support for self-developed interests and behavior, not assigned delivery goals.

Private continuity hosted integration is now implemented locally, superseding the offline-only note: opt-in dashboard condition, pinned native/structured provider contracts and restart/accounting tests. Final checks: 170 Python tests and five Node tests pass; JS syntax passes. See checkpoint 012 for proposed smoke/comparison and caveats. No paid inference, external publication or deployment performed. Next operational step requires explicit publishing/deployment authorization; current installed compact image does not contain these local edits.

## Latest memory result and offline follow-up

Live continuity smoke `482f6c21-a9db-44c6-ba31-3936e3752846` completed 18 decisions for 2,118 microdollars: no private updates, 12 moves/four waits/one invalid/one rejected empty-note read. No live save/reuse established. See checkpoint 013. User authorized offline preparation of diagnostic/reflection design; a seven-decision synthetic save/restart/exposure/clear diagnostic passes (`scripts/check_private_continuity.py`, artifact under releases/0.3). Scheduled reflection remains a documented design, not implemented. No additional inference, push, publication or deployment occurred in this preparation.

The separate four-decision `memory_diagnostic` condition is implemented (assigned save/wait/wait/readback, not spontaneous behavior). Dashboard enforces four decisions/closure off; provider profiles pin a distinct context identity. Tests: 172 Python/five Node plus JS syntax pass. Published as `ghcr.io/arod7533/ai-terrarium@sha256:dac4e950efcc3f9f563e892f7798a4a6e79ffe65c3e1a4b75a84762ff0b98f78` (source commit `0ab90b6`); operator confirmed installation in ZimaOS. See checkpoint 013.

## Live memory diagnostic result

Operator authorized a bounded paid run ($0.10 cap) through the dashboard. Run `e103a4b9-e84b-4d18-8e05-9ff86fd700b4` completed 4 decisions for 360 ledger microdollars ($0.00036), zero unresolved attempts, zero reservations, zero schema failures, zero world rejections. Version `shared-memory-diagnostic-v1`, provider OpenRouter, Mistral Small 3.2 / DeepInfra FP8, native tools, 256 output tokens.

Verified roundtrip: decision 1 saved exact marker `diagnostic-seed-cedar-17` via `update_private_record`; decisions 2–3 waited; decision 4 spoke the exact marker. Isolation confirmed: marker appears 0× in agent_2 and agent_3 contexts; in agent_1's readback context it appears exactly once, only at `.private_record.text`. The readback instruction never repeats the marker.

This establishes live tool compatibility and the private-channel mechanism end to end. It does not establish spontaneous memory use (the task was assigned), whether memory improves continuity, or identity development. The earlier 18-decision continuity smoke showed the model will not choose to remember when remembering costs a turn; this run shows it can when instructed. The fork remains: keep optional memory and compare models, or implement scheduled reflection (material scheduler change). No further inference authorized beyond this run.

## December 19 world repair continuation

See CURRENT-STATE review corrections and MINIMAL-WORLD-PLAN. First repair stage implemented locally: clear-world context with separated satiety/inventory/floor objects/visible local hunger, accurate automatic-consumption instructions; hosted shared manifests pin source rules fingerprint and unqualified historical resume fails closed before inference; deterministic food opportunity counts. UI groups current versus earlier experiments. Existing physics unchanged. Tests: 247 Python/five Node and JS syntax pass. No push, paid calls or deployment. Next: inspect exact provider request for clear-world, qualify model comprehension with bounded separately authorized diagnostic before changing incentives. Source fingerprint guard is conservative, not frozen historical reducers.

UI follow-up: decision rows now display full speech/public-message text, actual local listeners where state is available, readable transfer/move outcomes and rejection reasons. Added Conversation and messages outcome filter; private memory stays behind operator details. Text uses inert DOM textContent. Six Node inspector tests and JS syntax checks pass. Local only, not yet published/deployed; no rendered-browser test claimed.
