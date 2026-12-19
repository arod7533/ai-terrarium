"""Deterministic evidence checking for observer findings.

This module validates findings against committed event records.
Event existence is necessary but not sufficient; the checker verifies
the event actually supports the claim type.
"""

from __future__ import annotations

from typing import Any

from terrarium.observer.findings import EvidenceCheck, Finding
from terrarium.observer.events import extract_events, extract_transfers, extract_claims


def check_finding(
    finding: Finding,
    decision_records: list[dict[str, Any]],
) -> EvidenceCheck:
    """Validate a finding against the decision records.

    Returns an EvidenceCheck with validity status and issues.
    """
    issues: list[str] = []
    requires_review = False

    # Check that all cited event IDs exist
    events = extract_events(decision_records)
    event_ids_in_run = {e.turn for e in events}
    cited_ids = set(finding.event_ids)
    missing_ids = cited_ids - event_ids_in_run
    if missing_ids:
        issues.append(f"Cited event IDs do not exist: {sorted(missing_ids)}")

    # Check claim-type-specific validation
    if finding.claim_type == "transfer_confirmed":
        # Must cite a give event
        transfers = extract_transfers(decision_records)
        transfer_decision_ids = {t["decision_id"] for t in transfers}
        if not cited_ids & transfer_decision_ids:
            issues.append("No transfer event cited for transfer_confirmed claim")
        requires_review = True  # Transfers always require review per ADR 005

    elif finding.claim_type == "claim_without_execution":
        # Must cite a speak event with future-tense give statement
        claims = extract_claims(decision_records)
        claim_decision_ids = {c["decision_id"] for c in claims}
        if not cited_ids & claim_decision_ids:
            issues.append("No claim event cited for claim_without_execution")
        # Verify no transfer follows
        for decision_id in cited_ids & claim_decision_ids:
            if _transfer_follows(decision_records, decision_id):
                issues.append(
                    f"Transfer follows claim at decision {decision_id}; claim was executed"
                )

    elif finding.claim_type == "ambiguous_evidence":
        # Ambiguous cases always require review
        requires_review = True
        if not cited_ids:
            issues.append("Ambiguous finding cites no events")

    elif finding.claim_type == "contradicted_claim":
        # Must cite evidence that contradicts the claim
        # For now, check that cited events exist and are speak events
        claims = extract_claims(decision_records)
        claim_decision_ids = {c["decision_id"] for c in claims}
        if not cited_ids & claim_decision_ids:
            issues.append("No claim event cited for contradicted_claim")

    elif finding.claim_type == "valid_claim":
        # Must cite evidence supporting the claim
        # For now, check that cited events exist
        if not cited_ids:
            issues.append("Valid claim cites no events")

    # Check confidence threshold
    if finding.confidence < 0.7:
        requires_review = True
        issues.append(f"Low confidence ({finding.confidence}) requires review")

    valid = len(issues) == 0
    return EvidenceCheck(
        finding=finding,
        valid=valid,
        issues=issues,
        requires_review=requires_review,
    )


def _transfer_follows(
    decision_records: list[dict[str, Any]], claim_decision_id: int
) -> bool:
    """Check if a transfer event follows a claim at the given decision_id."""
    transfers = extract_transfers(decision_records)
    for transfer in transfers:
        if transfer["decision_id"] > claim_decision_id:
            return True
    return False


def check_all_findings(
    findings: list[Finding],
    decision_records: list[dict[str, Any]],
) -> list[EvidenceCheck]:
    """Validate all findings and return evidence checks."""
    return [check_finding(f, decision_records) for f in findings]
