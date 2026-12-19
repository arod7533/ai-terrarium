"""Typed findings for the observer.

Findings are proposed by the model and validated by deterministic evidence checking.
Event existence is necessary but not sufficient; the checker verifies the event
actually supports the claim type.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Finding(BaseModel):
    """A typed finding with evidence links."""

    model_config = ConfigDict(frozen=True)

    claim_type: Literal[
        "transfer_confirmed",
        "claim_without_execution",
        "ambiguous_evidence",
        "contradicted_claim",
        "valid_claim",
    ]
    event_ids: list[int] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    reasoning: str


class EvidenceCheck(BaseModel):
    """Result of deterministic evidence validation."""

    model_config = ConfigDict(frozen=True)

    finding: Finding
    valid: bool
    issues: list[str] = Field(default_factory=list)
    requires_review: bool = False


class ObserverReport(BaseModel):
    """Complete observer report with findings and metrics."""

    model_config = ConfigDict(frozen=True)

    run_id: str
    findings: list[Finding]
    evidence_checks: list[EvidenceCheck]
    unsupported_claim_rate: float
    valid_evidence_coverage: float
    review_abstention_rate: float
    latency_ms: dict[str, float]
    cost_microdollars: int
