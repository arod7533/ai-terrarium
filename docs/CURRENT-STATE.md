# Current state

Updated December 20, 2026. This document supersedes the archived handoff and release-driven roadmap.

## What exists

Three-resident deterministic world; typed movement, speech, object transfers and object-attached messages; finite strength/food; scoped observations; optional private records; SQLite persistence/replay; inference ledger/budget controls; private dashboard and inspector; separate observer workflow. Generational helpers exist, but transmission scoring and neutral artifact handling are incomplete.

Clear-world observations separate satiety, inventory, floor objects and nearby visible hunger. A source fingerprint blocks unqualified hosted shared-world resume. It is conservative protection, not frozen historical physics. Source edits can invalidate previously saved fingerprints.

## What the results establish

Runtime mechanics and some live tool compatibility work. Meaningful culture, relationships, institutions, and inherited useful knowledge have not been demonstrated. Scarcity-run rescue refusal cannot be measured when no immediate rescue opportunities occurred. See [results](RESULTS.md).

## Current local work

An offline delivery diagnostic uses a distinct context version, recorded scripted setup, fixed recipients, four courier opportunities, and effect-based scoring. It validates read-to-transfer chains, guesses, wrong recipients, unsupported speech, note revisions, target isolation, and SQLite restart/replay. It is not exposed through dashboard controls. A separate [CLI integration](DELIVERY-LIVE-RUN.md) now supports preview-only qualification and explicitly enabled bounded live execution; its first live batch has now completed, according to operator-pasted terminal output; raw action inspection is pending.

The offline harness implements the message-delivery experiment. Local tests also exercise the existing short pickup/move/give path; a separately assigned live grounding/short-plan profile is not yet implemented. Private-memory composition, renewable food, new planning/reflection calls, and further generations remain deferred.

## Deployment and spending

Published source: `a8d2c65a4e9ed473384807eb80d84baaf1c2ded8`. [CI passed](https://github.com/arod7533/ai-terrarium/actions/runs/50624331412), including the actual offline container diagnostic.

Image: `ghcr.io/arod7533/ai-terrarium@sha256:b3ca9ffd09ad3246d866d203670f56e753b04fdc4610d8b6b149be957ee11bbb`.

Operator terminal output confirms the installed source matches and container health is healthy. Zima UI rebuild failed; direct Compose update succeeded using the existing project `compose-2a10b100fd90dbc8`, config `/var/lib/casaos/apps/compose-2a10b100fd90dbc8/docker-compose.yml`. A configuration backup was requested at the same path plus `.before-a8d2c65`. Mounts and settings were preserved by replacing only the image reference. The UI failure's cause remains unknown.

Operator preview qualified Mistral Small 3.2 / DeepInfra FP8 in tools mode with a $0.009652 per-call reservation. The subsequent first live batch completed 24 calls for $0.002742 ledger spend. Informative evidence-linked delivery: 3/3. All three control parcels ended with resident_17, with no evidence-linked success. Actual control action sequences have not yet been retrieved: do not equate the negative score with correct abstention or infer motive. See [live result](results/delivery-live-01.md).

This batch is complete; no second batch or additional paid calls are authorized. The optional automatic updater is published but not installed. No need to install it before stopping.

## Next

Stop feature work here. First resume task: read-only inspection of the control courier decisions in `/data/delivery-live-01.sqlite`, alongside `/data/delivery-live-01.report.json`, on Zima. These files are separate from the dashboard database and are not exposed by the restricted inspection SSH helper. Use the command in [the handoff](HANDOFF.md); do not broaden the restricted key or delete/recreate the batch. Then record actual action chains before choosing any next experiment. Follow [the plan](PLAN.md), not historical next-step sections.

## Local verification

December 20: 272 Python tests, six Node inspector tests, JavaScript syntax and `git diff --check` pass. The offline CLI completed three scripted informative/control pairs with zero model calls and zero actual spend. These counts describe this checkout, not deployed behavior.

## Publishing and update preparation

The Docker build now includes diagnostic scripts, with an offline actual-container diagnostic in CI. Passing builds promote a stable channel. An optional host updater/timer resolves it to an immutable digest and preserves installed settings; see [ZimaOS updates](ZIMAOS-UPDATES.md). Installation on the actual host remains unverified.
