"""Event extraction from committed decision records.

Reads the authoritative decision ledger and extracts emitted events.
The world's `events` tuple is pruned to each resident's last 8 witnessed
events, so the full history must be reconstructed from decision records.
"""

from __future__ import annotations

from typing import Any

from terrarium.shared_world import Event


def extract_events(decision_records: list[dict[str, Any]]) -> list[Event]:
    """Extract all emitted events from decision records.

    Events are emitted when status is not "rejected" or "invalid_output".
    The full history is reconstructed by diffing state_before.events and
    state_after.events across consecutive records.
    """
    events: list[Event] = []
    prev_events: tuple[Event, ...] = ()

    for record in decision_records:
        state_before = record.get("state_before", {})
        state_after = record.get("state_after", {})
        result = record.get("result", {})

        # Parse events from state
        before_events = _parse_events(state_before.get("events", []))
        after_events = _parse_events(state_after.get("events", []))

        # New events are those in after but not in before
        # Since events are appended, we can diff by length
        if len(after_events) > len(before_events):
            new_events = after_events[len(before_events) :]
            events.extend(new_events)

        prev_events = after_events

    return events


def _parse_events(raw_events: list[dict[str, Any]]) -> tuple[Event, ...]:
    """Parse raw event dicts into Event objects."""
    events = []
    for raw in raw_events:
        try:
            events.append(Event(**raw))
        except Exception:
            # Skip malformed events; they shouldn't exist in committed records
            continue
    return tuple(events)


def extract_transfers(decision_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract all object transfer events (give actions)."""
    transfers = []
    for record in decision_records:
        result = record.get("result", {})
        if result.get("status") == "given":
            transfers.append(
                {
                    "decision_id": record.get("decision_id"),
                    "agent_id": record.get("agent_id"),
                    "object_id": result.get("object_id"),
                    "recipient": result.get("recipient"),
                    "turn": result.get("turn"),
                }
            )
    return transfers


def extract_claims(decision_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract all speech acts that might be claims."""
    claims = []
    for record in decision_records:
        result = record.get("result", {})
        if result.get("status") == "spoke":
            text = result.get("text", "")
            # Simple heuristic: look for future-tense give statements
            if "will give" in text.lower() or "going to give" in text.lower():
                claims.append(
                    {
                        "decision_id": record.get("decision_id"),
                        "agent_id": record.get("agent_id"),
                        "text": text,
                        "turn": result.get("turn"),
                    }
                )
    return claims


def check_transfer_follows_claim(
    decision_records: list[dict[str, Any]],
    claim_decision_id: int,
) -> bool:
    """Check if a transfer event follows a claim by the same agent.

    Returns True if the agent performed a give action after the claim.
    """
    claim_record = None
    for record in decision_records:
        if record.get("decision_id") == claim_decision_id:
            claim_record = record
            break

    if claim_record is None:
        return False

    claim_agent = claim_record.get("agent_id")
    claim_turn = claim_record.get("result", {}).get("turn")

    # Look for give actions by the same agent after the claim
    for record in decision_records:
        if record.get("decision_id") <= claim_decision_id:
            continue
        result = record.get("result", {})
        if result.get("status") == "given" and record.get("agent_id") == claim_agent:
            return True

    return False
