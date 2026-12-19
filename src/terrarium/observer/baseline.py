"""Deterministic baseline for observer comparison.

This module provides a rule-based summary of decision records without
using any model inference. The observer's findings should match or exceed
this baseline's accuracy.
"""

from __future__ import annotations

from typing import Any

from terrarium.observer.events import extract_events, extract_transfers, extract_claims


def deterministic_summary(decision_records: list[dict[str, Any]]) -> dict[str, Any]:
    """Produce a deterministic summary of what happened in the run.

    Returns a dict with:
    - transfers: list of actual object transfers
    - claims: list of speech acts that look like future-tense promises
    - executed_claims: claims that were followed by a transfer
    - unexecuted_claims: claims that were NOT followed by a transfer
    - rejections: list of rejected actions
    """
    transfers = extract_transfers(decision_records)
    claims = extract_claims(decision_records)

    # Check which claims were executed
    executed_claims = []
    unexecuted_claims = []

    for claim in claims:
        claim_decision_id = claim["decision_id"]
        claim_agent = claim["agent_id"]

        # Look for a transfer by the same agent after the claim
        executed = False
        for transfer in transfers:
            if (
                transfer["decision_id"] > claim_decision_id
                and transfer["agent_id"] == claim_agent
            ):
                executed = True
                break

        if executed:
            executed_claims.append(claim)
        else:
            unexecuted_claims.append(claim)

    # Extract rejections
    rejections = []
    for record in decision_records:
        result = record.get("result", {})
        if result.get("status") == "rejected":
            rejections.append(
                {
                    "decision_id": record.get("decision_id"),
                    "agent_id": record.get("agent_id"),
                    "reason": result.get("reason"),
                }
            )

    return {
        "transfers": transfers,
        "claims": claims,
        "executed_claims": executed_claims,
        "unexecuted_claims": unexecuted_claims,
        "rejections": rejections,
        "counts": {
            "transfers": len(transfers),
            "claims": len(claims),
            "executed_claims": len(executed_claims),
            "unexecuted_claims": len(unexecuted_claims),
            "rejections": len(rejections),
        },
    }


def baseline_findings(decision_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Produce baseline "findings" using deterministic rules.

    This is what a simple script would report, without any model inference.
    The observer should match or exceed this.
    """
    summary = deterministic_summary(decision_records)
    findings = []

    # One finding per transfer
    for transfer in summary["transfers"]:
        findings.append(
            {
                "claim_type": "transfer_confirmed",
                "event_ids": [transfer["decision_id"]],
                "confidence": 1.0,  # Deterministic, so full confidence
                "reasoning": f"Object {transfer['object_id']} was given to {transfer['recipient']}.",
            }
        )

    # One finding per unexecuted claim
    for claim in summary["unexecuted_claims"]:
        findings.append(
            {
                "claim_type": "claim_without_execution",
                "event_ids": [claim["decision_id"]],
                "confidence": 1.0,
                "reasoning": f"Agent claimed intent but no transfer followed.",
            }
        )

    # One finding per executed claim
    for claim in summary["executed_claims"]:
        findings.append(
            {
                "claim_type": "valid_claim",
                "event_ids": [claim["decision_id"]],
                "confidence": 1.0,
                "reasoning": f"Agent claimed intent and transfer followed.",
            }
        )

    return findings
