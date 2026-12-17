# Checkpoint 8: match the request to the action contract

The operator's first live native-tool run (`59ca3d6c-5b75-44b6-b74f-752643c7a5d9`) completed six decisions: three moves and three invalid outputs, with six dispatch markers, 124 microdollars ($0.000124) recorded cost, no unresolved attempts and no remaining reservations. This small sample does not establish a reliability rate.

Decision 2's supplied record shows the specific failure: the model returned fenced JSON containing `{"action":"wait"}`, with finish reason `stop` and no tool calls. The runtime correctly rejected it and left Room B unchanged while recording the billed 17 microdollars. The other two invalid responses have not been inspected, so their causes remain unknown.

The request used `tool_choice="auto"`, which permits ordinary assistant text, while the native-action parser requires one tool call. The new native treatment requests `required` and explicitly instructs the model to call move or wait. Waiting remains a valid choice; it uses the wait tool with empty arguments. Preflight requires the endpoint to declare support for required tool choice. Parallel calls are disabled only when that parameter is advertised; validation still rejects multiple calls.

The public [endpoint catalog](https://openrouter.ai/api/v1/models/mistralai/mistral-small-3.2-24b-instruct/endpoints) advertised required tool-choice support for the reviewed DeepInfra route when checked. Advertised support is not evidence that every live response will comply.

Native manifests now use `openrouter-v4-tools`, with tool-choice and parallel-control policy recorded. Existing native profiles cannot silently resume under the changed request policy. Structured manifests remain v3. Historical invalid outputs and charges are preserved; text is never repaired into a tool call.

Offline regressions exercise the SDK request and common persisted world loop: a genuine wait call produces a waited outcome; the reported fenced text remains invalid and billed; missing required-tool support fails preflight; changed profiles cannot silently resume. The subsequent bounded live native smoke is recorded below.

Interview explanation: schema validation protects state, but it cannot make an ambiguous generation contract reliable. Align the request with the parser, version the experimental treatment, preserve failed evidence and measure compliance separately from billing and transport success.


## Required-tool live result

After installing commit `797c50c` (image `sha256:a63b17e7258dc124f7d061da365bd2bfa1ec0770a33001e56a46ae892f131499`), the operator supplied results for run `7fd00e56-f2e3-44c5-949e-622562511479`: three decisions, three moved outcomes, three settled/dispatched attempts, 54 microdollars ($0.000054), no unresolved attempts or remaining reservation, and accounting unpaused. All three routing records reported direct attempt 1 through DeepInfra with the reviewed dated native model, no BYOK and an empty pipeline.

The detailed first decision shows one actual move tool call, finish reason `tool_calls`, null text content, legal Room A → Room B transition, 200 prompt tokens, 11 completion tokens and approximately 1,010 ms latency. Its reported provider cost was $0.0000172, conservatively rounded to 18 microdollars; each attempt recorded 18 microdollars. Full outputs, token usage and latency for decisions 2–3 were not supplied. The operator then confirmed completed live history/details remained visible after restarting the app without starting another run.

This is operator-supplied run evidence, not a downloaded database or invoice audit. Three successful decisions qualify this request path for the 0.1 compatibility smoke; they do not demonstrate a population reliability rate or establish that required mode caused the improvement over the earlier six-decision sample.
