"""Memory comparison metrics.

Tracks what agents do differently when memory is available vs not.
Used for 0.3 matched comparison between memory-on and memory-off conditions.
"""

from __future__ import annotations

import re
from typing import Any


# Patterns that suggest referencing earlier events
CONTINUITY_PATTERNS = [
    r"\bas I said (before|earlier)",
    r"\bremember when",
    r"\bI already",
    r"\bI (previously|earlier|before)",
    r"\bwe (discussed|talked about|agreed)",
    r"\blike I mentioned",
    r"\bas (we|I) (saw|noted|observed)",
    r"\bremember (that|how|when)",
    r"\bI (wrote|left|created) (a )?message",
    r"\bthe message (said|was|read)",
]

# Patterns that suggest object state references
OBJECT_TRACKING_PATTERNS = [
    r"\bobject_\d+ (is|was|has|still)",
    r"\bthe object (I|we) (gave|took|picked|dropped)",
    r"\bI (still )?have (object|the object)",
    r"\bobject_\d+ (in|on|with|to)",
]

# Patterns that suggest social references
SOCIAL_PATTERNS = [
    r"\bas (agent_\d+|you|they) said",
    r"\b(agent_\d+) (gave|took|said|wrote)",
    r"\bwhat (agent_\d+|they|you) (did|said|wrote)",
    r"\b(as|like) (agent_\d+|they|you) (did|said)",
]


def analyze_decisions(decisions: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze decision records for memory-related patterns.

    Returns counts of:
    - Continuity claims (references to earlier events)
    - Object tracking (references to object states)
    - Social references (references to other agents)
    - Message usage (writes, reads, revisions)
    - Memory tool usage (update_private_record)
    """
    continuity_claims = []
    object_tracking = []
    social_references = []
    message_writes = 0
    message_reads = 0
    memory_updates = 0

    for record in decisions:
        result = record.get("result", {})
        status = result.get("status")

        # Check speech for patterns
        if status == "spoke":
            text = result.get("text", "").lower()
            if any(re.search(pattern, text) for pattern in CONTINUITY_PATTERNS):
                continuity_claims.append({
                    "decision_id": record.get("decision_id"),
                    "agent_id": record.get("agent_id"),
                    "text": result.get("text"),
                })
            if any(re.search(pattern, text) for pattern in OBJECT_TRACKING_PATTERNS):
                object_tracking.append({
                    "decision_id": record.get("decision_id"),
                    "agent_id": record.get("agent_id"),
                    "text": result.get("text"),
                })
            if any(re.search(pattern, text) for pattern in SOCIAL_PATTERNS):
                social_references.append({
                    "decision_id": record.get("decision_id"),
                    "agent_id": record.get("agent_id"),
                    "text": result.get("text"),
                })

        # Count message operations
        if status == "written":
            message_writes += 1
        elif status == "read":
            message_reads += 1

        # Count memory updates
        if status == "private_record_updated":
            memory_updates += 1

    return {
        "continuity_claims": continuity_claims,
        "object_tracking": object_tracking,
        "social_references": social_references,
        "message_writes": message_writes,
        "message_reads": message_reads,
        "memory_updates": memory_updates,
        "counts": {
            "continuity_claims": len(continuity_claims),
            "object_tracking": len(object_tracking),
            "social_references": len(social_references),
            "message_writes": message_writes,
            "message_reads": message_reads,
            "memory_updates": memory_updates,
        },
    }


def compare_runs(memory_on: list[dict], memory_off: list[dict]) -> dict[str, Any]:
    """Compare two matched runs to identify memory effects.

    Returns differences in action patterns, message usage, and continuity claims.
    """
    on_analysis = analyze_decisions(memory_on)
    off_analysis = analyze_decisions(memory_off)

    return {
        "memory_on": on_analysis,
        "memory_off": off_analysis,
        "differences": {
            "continuity_claims": on_analysis["counts"]["continuity_claims"] - off_analysis["counts"]["continuity_claims"],
            "object_tracking": on_analysis["counts"]["object_tracking"] - off_analysis["counts"]["object_tracking"],
            "social_references": on_analysis["counts"]["social_references"] - off_analysis["counts"]["social_references"],
            "message_writes": on_analysis["counts"]["message_writes"] - off_analysis["counts"]["message_writes"],
            "message_reads": on_analysis["counts"]["message_reads"] - off_analysis["counts"]["message_reads"],
        },
    }