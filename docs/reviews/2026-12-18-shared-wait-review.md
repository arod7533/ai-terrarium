# Review: valid native calls, all-wait shared baseline

Reviewed saved live runs through restricted read-only inspection and the current request-rendering code. No paid calls or world changes were made during review.

## Observations

Run `8ba35bc7-d25c-4cc4-9c3d-1cb8aa7727d9` completed six decisions, all genuine wait calls with empty arguments; each resident acted twice. Cost: 557 microdollars. Run `09d52210-c418-4040-98cf-2a01438c6d1a` completed eighteen decisions, all genuine waits; each resident acted six times. Cost: 1,940 microdollars, 25,047 reported prompt tokens, 254 completion tokens, mean latency 1,114 ms. All eighteen attempts settled with direct first-attempt routing; there were no invalid outputs, world rejections, held reservations or unresolved dispatches.

The saved context exposes the available Room B exit, six floor objects and all three co-located residents. Feedback is initially absent, then correctly reports each actor's own prior wait. Recent events grow from zero to eight witnessed waits. No failed movement or transfer was being converted into a wait: returned tool calls themselves named wait with `{}` arguments.

The read-only API provides saved context, public output, spec and routing evidence, but does not return the complete persisted request or manifest. Transport-level request findings below come from current source rendering and offline request tests, not a retrieved raw HTTP request from this run.

## Findings

1. **Prompt asymmetry is a plausible confound.** Shared instructions end with “Waiting is valid.” The native system instruction gives wait a concrete `{}` example, while other actions receive parameter descriptions rather than equivalent examples. This corrects a real format failure, but is not behaviorally neutral evidence. There is no explicit instruction to prefer wait. The run cannot establish whether the emphasis caused the behavior.
2. **The baseline makes inactivity admissible.** No goal, reward, role or external need is assigned. A valid wait is not a failed task. The world has anonymous objects and no changing pressure. Continued inactivity may be a real outcome of this configuration; do not add anti-boredom steering and label it the unchanged baseline.
3. **History can reinforce an initial pattern.** All agents see others waiting, and their own prior result is a wait. This is a plausible feedback mechanism, not a demonstrated cause. Current context correctly reflects actual witnessed events.
4. **Live capability coverage remains narrow.** These samples qualify wait formatting, scheduling and accounting. They do not qualify live move, pick_up, drop, give, speak, read_note or write_note. Offline fixtures prove runtime effects, not that the live route uses every tool correctly.
5. **Do not extrapolate to a civilization.** Repeated turns in one run are not independent trials, and both runs use the same model and starting world. There is no observed coordination, memory benefit, social behavior or publication-worthy narrative. The improvement over the earlier malformed-output run is an encouraging observation across different prompt treatments, not a controlled causal estimate.

## Recommendation

Preserve these runs as baseline evidence. Before spending on a 120-turn repeat, implement a separately identified capability probe with explicit test tasks, expected outcomes, bounded cost and saved configuration. Exercise every tool, including a valid handoff and note read; keep probe goals out of baseline inhabitants. Use engine outcomes rather than a model judge to score those checks.

If capability checks pass, preregister a small comparison between the current instructions and a balanced argument-contract prompt covering all tools. Version the request policy and collect independent runs; compare malformed outputs, action distribution and cost. Do not choose a prompt merely because it produces more activity, and do not remove wait or repair other outputs into actions.

No prompt, model, world rule or historical record was changed as a result of this review. The baseline's behavior remains a result to explain, not an error to hide.
