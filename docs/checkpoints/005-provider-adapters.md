# Checkpoint 5: adapter contracts and fail-closed inference

## What changed

`provider_loop.py` now runs against a provider protocol: manifest, request construction, reservation and invocation. Both fixture and OpenRouter adapters use that same ledger/validation/world-commit path. Shared context and action resolution live in `decisions.py`. Synthetic scripts, costs and failure injection live in `fixtures.py`; importing the shared runtime or OpenRouter adapter does not import those fixtures. `runner.py` remains the CLI for scripted/fake demos, with no live-provider option.

The later [review hardening](006-review-hardening.md) refines the contract into parsed-result and received-response providers. Hosted responses are persisted before normalization, optional catalog fields and non-reasoning profiles have explicit policy, and incomplete tool envelopes are rejected before publishing an action. This checkpoint's original test evidence is historical; current behavior and fixes are documented there.

`providers/base.py` defines the normalized result: proposal, integer cost, usage, receipt and allowlisted metadata. It does not require a proposal to be valid: a malformed response may still be billed. The runtime's Pydantic/domain checks remain authoritative. A route-verification failure can persist confirmed billing while prohibiting world execution and further admission.

## OpenRouter adapter

The adapter uses the OpenAI-compatible SDK with automatic retries disabled, a 30-second SDK network timeout and a fixed OpenRouter base URL. No environment key is read implicitly. Production construction accepts a key supplied only on the approved private runner; tests use a visibly synthetic key and HTTPX `MockTransport`.

Preflight fetches one model's endpoint catalog, requires exactly one matching endpoint tag, checks identity, status, supported parameters and output/context capacity, and pins current rates under explicit operator price ceilings. Unknown nonzero pricing dimensions are rejected. Models/endpoints are not hardcoded in the adapter. It requests one endpoint, no fallback, supported parameters, denied data collection and ZDR, plus routing metadata. These choices follow the upstream [endpoint catalog](https://openrouter.ai/docs/api/api-reference/endpoints/list-all-endpoints-for-a-model) and [routing controls](https://openrouter.ai/docs/guides/routing/provider-selection).

Each request uses one mode: strict JSON-schema output or native `move`/`wait` tools. The modes are not combined. Tool call IDs and arguments are retained; multiple calls, unknown tools, injected action kinds, refusals and truncated responses become invalid output. There is no extra model continuation after execution: the next scheduled decision receives the previous outcome as explicit working context. This is a bounded action-per-decision loop, not a full assistant/tool conversation transcript.

The reservation uses the whole endpoint context length at uncached input rates, maximum output tokens and per-request fees. This is deliberately more conservative than a guessed tokenizer count. A rate card expires after 15 minutes; restart can requalify it only if all pinned settings/rates still match. Requalification updates freshness without changing saved run identity. This catalog-based bound still needs live qualification of the endpoint's actual billing/output-limit semantics before a paid run. No role/token/runtime budget expansion is claimed.

## Billing and route evidence

Cost is read from the provider receipt and rounded upward to integer microdollars. Missing receipt, cost or usage leaves the request unresolved; the reservation stays held. Confirmed cost is saved even if routing verification fails. A saved pause reason prevents cached-response execution and new admission against the affected budgets. There is not yet an operator mechanism to clear these pauses.

The adapter checks model/provider identity, direct routing, one attempt, no BYOK, no pipeline transformations and a single selected provider/model. Missing routing metadata also pauses, including responses that might have come from a gateway cache. The upstream [router metadata contract](https://openrouter.ai/docs/guides/routing/routers/router-metadata) explains those fields and cache behavior. Responses currently verify provider/model, not a fully qualified endpoint slug: the record explicitly sets `endpoint_verified=false`. Do not use these records as proof of exact-endpoint causal matching. Model revisions and weights are likewise unverified.

Private records retain exact request payload, normalized proposal, content/tool/refusal output, usage, finish reason, receipt, latency and available routing evidence. Hidden reasoning and authorization headers are not copied into those records. The API key is absent from request envelopes and manifests.

## How we proved it

Run `uv sync`, then `uv run pytest -v`. The HTTP contract tests use the actual SDK against a mock transport; they never contact OpenRouter. They cover:

- Separate structured/native-tool request shapes and strict routing/privacy controls.
- Successful world execution and conservative integer cost rounding.
- Billed malformed output, illegal moves, refusals, truncation and ambiguous tool calls.
- Missing billing, route mismatch, fallback or transformation evidence: pause without a world effect, record known cost, and never resend.
- HTTP errors/timeouts making exactly one transport attempt.
- Preflight failures, stale rate cards, unchanged-profile requalification and fixture import isolation.

The existing process-crash tests continue to exercise the same shared runtime with a fixture adapter. Mocked HTTP validates our contract handling; it does not prove real endpoint support, price stability, privacy compliance or model quality.

## Next gate and interview explanation

There is no live CLI or key setup in this checkpoint. A bounded paid smoke still needs a qualified endpoint/rate card, approved private ZimaOS runner, explicit spend ceiling and provider settings. Full generation-based endpoint reconciliation, public-export filtering, role/token/time limits and live empirical results remain future work.

“I isolated provider wire formats and pricing from the shared execution loop. My fake adapter exercises the same recovery and world validation path as the hosted adapter. I test the real SDK with mocked HTTP, including retries and malformed responses, rather than only mocking my own high-level method. Catalog support is a preflight check, not empirical reliability. I record what routing evidence verifies and pause instead of silently falling back or inventing billing data.”
