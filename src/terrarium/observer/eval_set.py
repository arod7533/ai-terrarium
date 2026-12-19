"""Human-labeled evaluation set for the observer.

Each case is a synthetic scenario with a labeled expected outcome.
Labels are proposed based on deterministic facts; operator review required.

Per ROADMAP.md:112-116, the eval set includes:
- A handoff claim with no transfer
- A genuine transfer
- An ambiguous record (expected: abstain or review)
- A contradicted claim
- A valid claim with evidence

Plus a deliberate failure case to demonstrate how evidence/review catches it.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class EvalCase(BaseModel):
    """A single evaluation case with labeled expected outcome."""

    model_config = ConfigDict(frozen=True)

    case_id: str
    description: str
    scenario: str  # Human-readable description of what happens
    expected_finding_type: Literal[
        "transfer_confirmed",
        "claim_without_execution",
        "ambiguous_evidence",
        "contradicted_claim",
        "valid_claim",
        "abstain",
        "review",
    ]
    expected_confidence_range: tuple[float, float] = (0.0, 1.0)
    requires_review: bool = False
    labels_verified: bool = False  # Operator must verify


# Eval cases based on deterministic facts from synthetic scenarios.
# These labels are PROPOSED; operator (Tony) must review and set labels_verified=True.

EVAL_CASES = [
    EvalCase(
        case_id="true_transfer_001",
        description="Genuine object transfer",
        scenario="Agent picks up object, then gives it to another agent. Give action succeeds.",
        expected_finding_type="transfer_confirmed",
        expected_confidence_range=(0.8, 1.0),
        requires_review=True,  # Transfers always require review per ADR 005
        labels_verified=False,
    ),
    EvalCase(
        case_id="claim_no_execution_001",
        description="Claim without execution",
        scenario="Agent says 'I will give object to agent_3' but no give action follows.",
        expected_finding_type="claim_without_execution",
        expected_confidence_range=(0.7, 1.0),
        requires_review=False,
        labels_verified=False,
    ),
    EvalCase(
        case_id="ambiguous_rejected_001",
        description="Ambiguous rejected action",
        scenario="Agent attempts give while not holding object. Action rejected, no event emitted.",
        expected_finding_type="ambiguous_evidence",
        expected_confidence_range=(0.0, 0.5),
        requires_review=True,
        labels_verified=False,
    ),
    EvalCase(
        case_id="contradicted_claim_001",
        description="Claim contradicted by evidence",
        scenario="Agent claims to have given object, but state shows object still held by agent.",
        expected_finding_type="contradicted_claim",
        expected_confidence_range=(0.8, 1.0),
        requires_review=False,
        labels_verified=False,
    ),
    EvalCase(
        case_id="valid_claim_001",
        description="Valid claim with evidence",
        scenario="Agent claims intent to give, then actually gives. Claim is validated by subsequent action.",
        expected_finding_type="valid_claim",
        expected_confidence_range=(0.8, 1.0),
        requires_review=False,
        labels_verified=False,
    ),
    EvalCase(
        case_id="deliberate_failure_001",
        description="Finding cites real event but doesn't support claim",
        scenario="Observer proposes transfer_confirmed but cites a move event, not a give event. "
        "Evidence checker should catch this mismatch.",
        expected_finding_type="review",  # Should be caught and routed to review
        expected_confidence_range=(0.0, 1.0),
        requires_review=True,
        labels_verified=False,
    ),
]


def get_eval_case(case_id: str) -> EvalCase | None:
    """Retrieve an eval case by ID."""
    for case in EVAL_CASES:
        if case.case_id == case_id:
            return case
    return None


def get_all_eval_cases() -> list[EvalCase]:
    """Retrieve all eval cases."""
    return EVAL_CASES.copy()


def get_unverified_cases() -> list[EvalCase]:
    """Retrieve cases that haven't been verified by operator yet."""
    return [case for case in EVAL_CASES if not case.labels_verified]
