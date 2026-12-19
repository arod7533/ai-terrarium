"""Observer provider contract for proposing typed findings.

The observer reads committed decision records and proposes findings.
This module defines the provider interface and implementations.

Per ADR 005: the observer is read-only and cannot affect the simulation.
Per ROADMAP.md:114: use the existing inference ledger, no extra server.
"""

from __future__ import annotations

import json
from typing import Any, Protocol

from pydantic import BaseModel, Field

from terrarium.observer.findings import Finding


class ObserverProvider(Protocol):
    """Provider that proposes findings from decision records."""

    def manifest(self) -> dict: ...
    def propose(self, decision_records: list[dict[str, Any]]) -> list[Finding]: ...


class ScriptedObserverProvider:
    """Deterministic provider that matches the baseline findings.

    This is for testing and as a fallback when no model is configured.
    It produces the same findings as the deterministic baseline.
    """

    def manifest(self) -> dict:
        return {
            "provider": "scripted-observer-v1",
            "synthetic": True,
            "description": "Deterministic baseline findings for testing",
        }

    def propose(self, decision_records: list[dict[str, Any]]) -> list[Finding]:
        from terrarium.observer.baseline import baseline_findings

        findings = []
        for raw in baseline_findings(decision_records):
            findings.append(
                Finding(
                    claim_type=raw["claim_type"],
                    event_ids=raw["event_ids"],
                    confidence=raw["confidence"],
                    reasoning=raw["reasoning"],
                )
            )
        return findings


class ObserverFindingProposal(BaseModel):
    """A single finding proposed by the model."""

    claim_type: str
    event_ids: list[int] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str


class ObserverResponse(BaseModel):
    """Complete response from the observer model."""

    findings: list[ObserverFindingProposal] = Field(default_factory=list)
    reasoning: str = ""


class OpenRouterObserverProvider:
    """Bounded OpenRouter provider for observer findings.

    This makes one model call per observer run, not per decision.
    It uses the existing inference ledger pattern for bounded accounting.
    """

    def __init__(
        self,
        client,
        *,
        model: str,
        endpoint: str,
        prompt_ceiling: str,
        completion_ceiling: str,
        max_output_tokens: int = 512,
        run_id: str = "observer",
    ):
        self.client = client
        self.model = model
        self.endpoint = endpoint
        self.prompt_ceiling = prompt_ceiling
        self.completion_ceiling = completion_ceiling
        self.max_output_tokens = max_output_tokens
        self.run_id = run_id
        self._profile = {
            "provider": "openrouter-observer-v1",
            "synthetic": False,
            "model": model,
            "endpoint": endpoint,
            "max_output_tokens": max_output_tokens,
        }

    def manifest(self) -> dict:
        return dict(self._profile)

    def _build_prompt(self, decision_records: list[dict[str, Any]]) -> dict:
        """Build the observation prompt from decision records.

        Includes only committed events and state transitions, never
        hidden reasoning or inhabitant private contexts.
        """
        from terrarium.observer.events import extract_events, extract_transfers, extract_claims

        events = extract_events(decision_records)
        transfers = extract_transfers(decision_records)
        claims = extract_claims(decision_records)

        # Summarize the run for the observer
        summary = {
            "total_decisions": len(decision_records),
            "events": [
                {
                    "turn": e.turn,
                    "status": e.status,
                    "agent_id": e.agent_id,
                    "object_id": getattr(e, "object_id", None),
                    "text": getattr(e, "text", None),
                }
                for e in events
            ],
            "transfers": transfers,
            "claims": claims,
            "claim_types": [
                "transfer_confirmed",
                "claim_without_execution",
                "ambiguous_evidence",
                "contradicted_claim",
                "valid_claim",
            ],
        }

        instructions = (
            "You are an read-only observer analyzing a committed event record from a multi-agent simulation.\n"
            "Your task is to propose typed findings with evidence links.\n\n"
            "Available claim types:\n"
            "- transfer_confirmed: An object was actually transferred (give action succeeded)\n"
            "- claim_without_execution: An agent claimed intent to transfer but no transfer followed\n"
            "- ambiguous_evidence: Evidence is unclear or contradictory\n"
"- contradicted_claim: A claim was contradicted by state evidence\n"
            "- valid_claim: A claim was validated by subsequent evidence\n\n"
            "For each finding, cite the decision IDs (turn numbers) that support it.\n"
            "Event existence is necessary but not sufficient; the event must actually support the claim.\n"
            "If evidence is ambiguous, propose ambiguous_evidence with low confidence.\n\n"
            "Respond with JSON matching this schema:\n"
            '{"findings": [{"claim_type": "...", "event_ids": [1, 2], "confidence": 0.9, "reasoning": "..."}], "reasoning": "..."}'
        )

        return {
            "model": self.model,
            "max_tokens": self.max_output_tokens,
            "stream": False,
            "messages": [
                {"role": "system", "content": instructions},
                {"role": "user", "content": json.dumps(summary)},
            ],
            "response_format": {"type": "json_object"},
            "provider": {
                "only": [self.endpoint],
                "allow_fallbacks": False,
                "require_parameters": True,
                "data_collection": "deny",
                "zdr": True,
            },
        }

    def propose(self, decision_records: list[dict[str, Any]]) -> list[Finding]:
        """Propose findings using the model.

        This makes one bounded model call. The caller is responsible
        for budget accounting via the inference ledger.
        """
        prompt = self._build_prompt(decision_records)

        # Make the model call
        response = self.client.chat.completions.create(**prompt)

        # Parse the response
        content = response.choices[0].message.content
        if not content:
            return []

        try:
            data = json.loads(content)
            observer_response = ObserverResponse.model_validate(data)
        except (json.JSONDecodeError, ValueError):
            # Malformed response; return empty findings
            return []

        findings = []
        for proposal in observer_response.findings:
            # Validate claim type
            valid_types = {
                "transfer_confirmed",
                "claim_without_execution",
                "ambiguous_evidence",
                "contradicted_claim",
                "valid_claim",
            }
            if proposal.claim_type not in valid_types:
                continue

            findings.append(
                Finding(
                    claim_type=proposal.claim_type,
                    event_ids=proposal.event_ids,
                    confidence=proposal.confidence,
                    reasoning=proposal.reasoning,
                )
            )

        return findings