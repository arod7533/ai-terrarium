# ADR 010 — OpenRouter behind a provider-neutral inference adapter

Status: Proposed; does not authorize account setup, credit purchase or application code.

## Decision

Use the OpenAI-compatible Python SDK and OpenRouter Chat Completions for the first hosted backend. Keep scripted inference for tests and local development; keep Ollama a separately testable future backend. Models can be configured per civilization, agent and observer/evaluator; manifests resolve and pin those choices before a run. Store the API key only on the private ZimaOS runner. A price/route preflight, synthetic-only prompts, and no accessible execution/network tools remain required.

For controlled runs use one model ID and one eligible endpoint restriction; no automatic provider or model fallback, no SDK transport retries, no gateway response cache or plugins. Require declared parameters and enforce data handling and price policy. Verify actual model/provider metadata; if unverified, fail preflight or mark the arm unfit for causal comparison. Changes become explicit experiments, not hidden fallback.

Terrarium's SQLite application ledger owns reservations, hard admission, reconciliation and pause behavior across calls and roles. OpenRouter key caps and prepaid credits are backstops, not an atomic gate. Unknown dispatch retains the reserve; normal output validation is mandatory even on strict-schema servers. No need for LiteLLM or another gateway.

## Validation

Use a low-cost [benchmark and rate card](../MODEL-STRATEGY.md) and keep the original scripted, proof and teach-back gate. Demonstrate both structured-output and native-tool modes separately, exact actual routing where available, billed usage, and deliberate failing fixtures that cannot alter world state or repeat an uncertain paid request. Do not call catalog support measured reliability.
