# Checkpoint 11: motivation is an explicit experimental variable

The original baseline assigned no goal and prominently explained wait. Two subsequent live native runs completed with genuine wait calls throughout: six decisions (`8ba35bc7`) and eighteen (`09d52210`). The latter cost 1,940 microdollars and had no invalid outputs or unresolved attempts. The [review](../reviews/2026-12-18-shared-wait-review.md) records why this is evidence of inactivity under a specific prompt, not a broken scheduler or proof that agents cannot interact.

The operator authorized a broad curiosity motivation and another bounded 18-decision experiment. The new condition says:

> You are an inhabitant of a persistent world shared with other inhabitants. Explore your surroundings and develop an understanding of the world through your observations and actions. You may interact with objects and other inhabitants, communicate, and leave notes. You decide what to investigate and how to respond. No social role or cooperation requirement is assigned.

Common boundaries still limit observations and treat speech/note text as untrusted claims. Waiting remains legal. No action sequence, reward, persona, leadership, cooperation or narrative outcome is prescribed. This is an assigned exploration motivation, not a goal-free baseline.

## Version and comparison boundaries

The original `shared-v1` context and its existing native instructions remain unchanged. New `shared-explore-v1` and `shared-balanced-v1` context identities select exploration and a balanced no-goal control respectively. The balanced control and exploration use identical tool definitions and generic argument-format instructions, with semantic descriptions and no wait-specific example in the system instruction. They differ in motivation. These identities and conditions are frozen in each run manifest and refused if changed on resume. World rules remain `shared-v1`; neither state schema nor physics changes.

Comparing the new exploration run to the historical all-wait run cannot isolate a curiosity effect, because format guidance also changed. It is an exploratory observation. A future controlled comparison must run the balanced baseline too, with replication and identical operational settings. No baseline has been rewritten.

## Planned live run

[exploration-18-v1.json](../../experiments/exploration-18-v1.json) fixes three agents, 18 total decisions, the previously qualified Mistral/DeepInfra route, native tools, 256 output tokens, $0.10 maximum run allowance and no route closure. Preflight must still qualify current prices/privacy/parameters. Report all outcomes, including inactivity, failures and cost. An active result is not automatically a useful or interesting one. No claimed live result exists until the newly configured run is executed and inspected.

Automated checks prove matching tool contracts between treatments, unchanged effects for the same action, explicit profile mismatch rejection, durable context identity and dashboard selection. Synthetic actions remain fixtures, not curiosity measurements. The inspection SSH key permits only GET status/run commands and cannot deploy or launch the experiment. Initial deployment and run submission still require the authorized operator's app controls unless another explicitly scoped mechanism is established.
