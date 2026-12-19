"""Descriptive run measurements; no model judge or inference required."""

from collections import Counter
from math import ceil


def measure(records):
    count = len(records)
    outcomes = Counter(r["result"]["status"] for r in records)
    invalid, rejected = outcomes["invalid_output"], outcomes["rejected"]
    latencies = sorted(r["latency_ms"] for r in records if r.get("latency_ms") is not None)
    usage = [r.get("usage", {}) for r in records]
    def tokens(key):
        values = [u[key] for u in usage if type(u.get(key)) is int]
        return {"total": sum(values), "reported_decisions": len(values)}
    return {"denominator": "committed_decisions", "decisions": count,
        "executed_actions": count - invalid - rejected, "schema_failures": invalid,
        "world_rejections": rejected,
        "executed_action_rate": (count - invalid - rejected) / count if count else None,
        "schema_valid_rate": (count - invalid) / count if count else None,
        "by_agent": {actor: dict(Counter(r["result"]["status"] for r in records if r["agent_id"] == actor))
                     for actor in sorted({r["agent_id"] for r in records})},
        "object_transfers": outcomes["given"], "utterances": outcomes["spoke"],
        "message_reads": outcomes["read"], "message_writes": outcomes["written"],
        "prompt_tokens": tokens("prompt_tokens"), "completion_tokens": tokens("completion_tokens"),
        "latency_ms": {"samples": len(latencies),
            "mean": sum(latencies) / len(latencies) if latencies else None,
            "p95_nearest_rank": latencies[ceil(.95 * len(latencies)) - 1] if latencies else None}}
