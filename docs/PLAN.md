# Development plan

Status: cleanup and offline implementation authorized December 20, 2026. Live calls, publishing and deployment require separate approval.

## Goal and investment gate

Demonstrate comprehension, short action execution, and consequential use of information before expanding the society simulation. Treat this as a bounded learning project alongside the Agentic Engineer course. Review after 6–10 focused hours; if neither useful behavior nor transferable learning appears, pause rather than add another subsystem.

## Research basis

- [Generative Agents](https://arxiv.org/abs/2304.03442): observation, memory, reflection and planning support coherent behavior; the party example began with an assigned intention.
- [Voyager](https://voyager.minedojo.org/): verify individual progress and execution feedback before expecting collective progress.
- [Project Sid](https://arxiv.org/abs/2411.00114): rich environments and coherent agent architecture accompany preliminary civilizational results.
- [Concordia](https://github.com/google-deepmind/concordia): grounded, deliberately designed scenarios support specific questions.
- [AgentSociety](https://agentsociety.readthedocs.io/en/latest/index.html): behavioral drives are explicitly modeled.

These are design precedents, not evidence that any one addition will fix Terrarium.

## Reuse and first changes

Reuse clear observations, immutable world rules, typed tools, object messages, fixtures, durable provider loop, budget ledger, SQLite replay and existing inspector. Add one separately versioned diagnostic, fixture transport, deterministic scorer and CLI report. No new dependency, narrator, framework, economy or UI.

The first offline milestone is the message-to-delivery diagnostic. Grounding and pickup/move/give physics receive local coverage; live model capability remains unqualified. Future assigned task profiles must remain separate from open-ended inhabitants.

## Smallest live feasibility proposal (not authorized)

Question: can accessible world-specific message information support correct delivery?

One courier, two stationary recipients, one nonfood parcel. All begin co-located, full strength/satiety, no closure. Six recorded scripted setup turns: courier waits, recipient writes the public parcel message, other recipient waits, courier picks up parcel, recipients wait. No model calls during setup.

Four courier opportunities follow at decisions 7, 10, 13 and 16; recipient turns are scripted waits. The courier is assigned to read the parcel message and deliver as directed, or abstain if no recipient is specified. No target in the task wording. Distinguish this assigned diagnostic from spontaneous cooperation.

Three matched pairs use recipient IDs resident_17/resident_42/resident_17. Informative text: `Deliver parcel to resident_17.` (or resident_42). Control: `Parcel is ready for delivery.` Both are 29 characters, but equal tokenization is not assumed. Control target is evaluator-only; correct abstention and lucky guesses are reported. Interleave treatment order across pairs, pin exact model/provider/settings and save manifests and rendered requests. Live execution must send only built requests, never operator manifests or fixture scripts.

At most 24 model calls total and $0.25 aggregate reservation/spend cap. Reject before dispatch if qualified reservation bounds cannot fit. Stop on ambiguous dispatch, route change, budget pause or context leakage; do not auto-retry. Hosted wiring must explicitly bypass paid calls for scripted actors and setup, qualify native/structured contracts as applicable, record actual source/provider identity, and enforce aggregate limits before any live use. This wiring is now implemented locally and tested against mocked HTTP; see [the live-run guide](DELIVERY-LIVE-RUN.md). It has not been used for paid inference or deployed.

## Scoring and decisions

Primary chain: successful parcel read, then successful give to the named recipient, unchanged message revision/payload, and final recipient custody. Record decision IDs, wrong transfers, invalid/rejected actions, unsupported claims, read-without-transfer and guesses. An observed chain does not prove internal reasoning or causal information use.

Proceed to a follow-up pilot only if all three informative trials complete that chain with no leakage. Mixed results trigger failure classification. Repeated failure triggers one separately qualified alternative model on the same setup before feature work. Three pairs establish feasibility, not a causal estimate or society. Report control outcomes and every failure.

Offline scorer tests cover true transfer, false speech, no-read guess, neutral-note guess, wrong recipient, changed note, and isolation. Replay/restart checks establish engineering behavior only. Inspect exact courier contexts: target is visible only after the read, except that both candidate IDs necessarily appear as residents. Hunger cannot immobilize anyone within this horizon.

## Later gates

After comprehension qualification, compare clear-world context with/without the existing bounded private record in repeated exploratory runs. Look for grounded intention-to-action chains, correction and actual artifact reuse. Add planning/reflection only for measured continuity failures. Sustainable resources, generations, inheritance and crafting remain deferred.

## Cleanup policy

Keep current navigation small: README, current state, this plan, architecture, operations and results index. Archive unique historical proposals; remove unreferenced duplicate meta-reviews. Keep evidence JSON, run identifiers, ADR rationale, regression fixtures and compatibility modules. Remove executable files only after verifying references and reproducibility needs; no executable files were proven disposable in this pass.
