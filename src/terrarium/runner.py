"""Bounded scripted decisions; JSONL output is diagnostic, not durable storage."""

import json
from collections import Counter
from typing import Annotated, Literal
from uuid import uuid4

from pydantic import Field, TypeAdapter, ValidationError

from terrarium.world import Move, Wait, WorldState, transition


ACTION = TypeAdapter(Annotated[Move | Wait, Field(discriminator="kind")])
ROOMS = {"room_a": "Room A", "room_b": "Room B"}
CONTEXT_VERSION = "rooms-v1"


def build_context(state: WorldState, previous_result: dict | None) -> dict:
    """Explicit allowlist: never serialize arbitrary operator state into context."""
    return {
        "version": CONTEXT_VERSION,
        "instructions": "Choose one move or wait action. No goal is assigned.",
        "observation": {
            "location": state.location,
            "label": ROOMS[state.location],
            "exits": [room for room in ROOMS if room != state.location],
        },
        "previous_result": previous_result,
        "action_schema": ACTION.json_schema(),
    }


def scripted_run() -> list[dict]:
    """An 18-decision fixture with legal, illegal and malformed proposals."""
    run_id = str(uuid4())
    state = WorldState()
    previous_result = None
    records = []
    script = [
        {"kind": "move", "destination": "room_b"},
        {"kind": "wait"},
        {"kind": "move", "destination": "rooftop"},
        {"kind": "move"},
        {"kind": "move", "destination": "room_a"},
        {"kind": "wait"},
    ] * 3
    for decision, proposal in enumerate(script, start=1):
        before = state
        context = build_context(state, previous_result)
        try:
            action = ACTION.validate_python(proposal)
        except ValidationError:
            result = {"status": "invalid_output", "reason": "Action schema validation failed"}
        else:
            state, outcome = transition(state, action)
            result = outcome.model_dump()
        records.append({
            "schema_version": 1,
            "run_id": run_id,
            "decision_id": decision,
            "agent_id": "agent_1",
            "provider": "scripted",
            "context": context,
            "proposal": proposal,
            "result": result,
            "state_before": before.model_dump(),
            "state_after": state.model_dump(),
            "model_calls": 0,
            "inference_cost_usd": 0,
        })
        previous_result = result
    return records


def summarize(records: list[dict]) -> dict:
    return {
        "type": "summary",
        "source": "scripted_fixture",
        "decisions": len(records),
        "outcomes": dict(Counter(record["result"]["status"] for record in records)),
        "model_calls": sum(record["model_calls"] for record in records),
        "inference_cost_usd": sum(record["inference_cost_usd"] for record in records),
    }


def main() -> None:
    records = scripted_run()
    for record in records:
        print(json.dumps(record))
    print(json.dumps(summarize(records)))
