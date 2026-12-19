# Project status review — December 19, 2026

## Evidence checked

Clean checkout at `62817a4`. Read CURRENT-STATE, THE-OBJECTIVE, handoff, roadmap, research protocol, memory/turnover results, food results and relevant context/world/version-dispatch implementations. Restricted SSH status: idle; latest two food runs completed. Failed run `259eb6fc` has zero attempts, charges, reservations and committed decisions. No new inference or publishing initiated.

Local validation: 243 Python tests, five Node inspector tests and JS syntax check pass. This does not establish exact installed image identity: CURRENT-STATE and HANDOFF name different image digests. The restricted endpoint does not expose container digest.

## Latest directly verified runs

- `2ba22dbf-9524-4c16-a028-32911c1c2792`: 120 decisions, 15,697 microdollars, 65 waits/30 moves/12 pickups/11 utterances/two invalid outputs. Zero transfers or message reads/writes. Twelve food objects initially; final food levels all three. Zero unresolved attempts/reservations.
- `a25589d1-fc9a-46d7-82bf-51f8c9f62fb9`: 120 decisions, 15,554 microdollars, 52 waits/38 moves/22 utterances/seven pickups/one immediate eat. No invalid/rejected decisions, transfers or message reads/writes. Eight food objects initially; none remaining; all final food levels zero. Zero unresolved attempts/reservations. Closure disabled in both runs.

For each scarcity-run pre-action state, counted an available rescue when the acting resident held an `is_food` object and another resident in its room had food_level zero. Count: **zero**. This definition measures immediate rescue, not every possible preventive transfer or multi-turn plan. No give occurred, but zero rescues over zero immediate opportunities is N/A, not a measured refusal rate.

All residents started in room_a in both runs. Starting them together is not a new treatment and does not ensure later co-location. Some speech contradicts inventory: scarcity turn 35 claims three food items with no carried objects; turn 118 offers food with no carried objects and food_level one. These are compatible with confusion between satiety and inventory, but do not prove its cause. Turn 118 cannot support the assertion that an available rescue was refused.

## Corrections to interpretation

Food caused executable resource interaction in these samples; it did not demonstrate interdependence, social learning or institutions. Independent gathering can suffice while food exists. Zero satiety disables movement, not life; do not report death/extinction. Finite nonrenewing supplies mechanically limit the horizon; sharing cannot produce additional food.

The claim that agent_3 remained starving after turn 60 conflicts with the same report's immediate-eat event and later hunger table. Reconstruct the full trajectory before reporting duration.

The memory closure note reports narrow measured null outcomes; those are not proof that memory changes nothing or is not a bottleneck. Keyword-based measures can miss continuity. The turnover pilot had no artifacts, so transmission effectiveness is not measurable. `measure_transmission` is currently a placeholder returning zero, and neutral artifact visibility is a placeholder; a zero score there is not a measured negative result.

## Reliability concern before more experiments

`shared_world.py` now contains survival fields/physics under shared-v1. Domain dispatch maps both shared-lifeboat-v1 and v2 to the current LifeboatRules. Changed world defaults, message tools and survival rules can alter reconstructed historical contexts/effects. Read-only recorded replay can still succeed because it does not execute reducers; that does not establish safe historical resume. Freeze/version physics, initial-state constants, schemas and context behavior, or explicitly disallow resume of incompatible historical profiles. Add golden historical manifest/context/effect checks. Do not repair saved histories or automatically retry failed/paused runs.

## Recommendation

Continue the project, but pause feature expansion and further paid batches while repairing measurement and version boundaries. Do not add a giving reward or cooperation directive to remedy this result; those would select the behavior rather than locate the bottleneck.

1. Implement an offline evidence assessment: held food versus satiety, legal transfer/rescue opportunities, witnessed offers/requests, automatic consumption, and exact outcome chains. Include seeded positive/negative cases. Keep inaccessible resources and no-opportunity cases explicit.
2. Qualify world-version compatibility and record actual deployed source identity. Reconcile stale docs; retain historical notes with clear superseding status.
3. Prepare a separate short, asymmetric diagnostic snapshot with an actual co-located donor/recipient opportunity and explicit observation of carried inventory. Test give compatibility under an assigned diagnostic first if needed. This is not a neutral emergence result.
4. For the next exploratory behavioral comparison, hold that world/context fixed and compare the current model with one separately qualified alternative, with repeated short runs and predeclared counts/cost limits. Revalidate exact route/catalog rather than trusting the dated model shortlist. No inference authorization is implied.

Use multiple possible outcomes—transfer, retention, negotiation, avoidance, accurate requests—not first give as the sole definition of success. Scarcity is a possible seed, not a requirement to engineer cooperation. Delay RAG, further generations, inheritance, economy and automatic narration until there is behavior/information worth preserving or a specific measured limitation they address.
