# ADR 004 — Tools, MCP, skills and bounded delegation

Status: Proposed

## Context
The learning objective includes native tool calling, standardized capability protocols, reusable skills and dynamic agent lifecycles without exposing real systems.

## Decision
Implement typed Python tool handlers behind an authorization and validation boundary. Native tool calls may select one world action and optional utterance per turn. Tool results become subsequent observations; extra inference/tool loops are explicitly budgeted. Keep the 0.1 native tool and structured-output modes separate; both use the same strict runtime validation and only Python executes actions. Later expose selected handlers through the official MCP Python SDK and consume them through a client adapter, only after direct handlers are tested. Use server-bound identity and session-scoped access; never trust agent-provided identity or permissions. Expose a separate read-only observer MCP endpoint; admin controls remain separate and require approval. Skills are versioned Markdown instruction bundles that cannot grant permissions. Optional scout requests spawn a fixed worker template with a parent task, scoped observations, six scheduled decisions taken from the same generation budget, no recursion and no added privileges. Record parent, task, lifecycle and evidence-linked result. One scout per run initially; reject late requests that cannot fit.

## Alternatives
MCP from the first turn, unrestricted tool discovery, shell access, independently spawned containers per agent, multi-framework orchestration in one execution path.

## Consequences
MCP adds protocol and authorization complexity without changing world semantics. Tools and skills influence behavior, so compare enabled and disabled conditions separately. A scout has an assigned task, unlike baseline inhabitants.

## Validation
Direct and MCP handler parity; denied cross-agent reads; invalid arguments and prompt-injection tests; scout expiry, no recursive recruitment and exact budget accounting.
