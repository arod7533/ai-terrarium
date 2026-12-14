"""Context construction and domain validation shared by all provider runtimes."""

from typing import Annotated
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


def resolve_decision(run_id, decision, state, previous_result, proposal):
    context = build_context(state, previous_result)
    before = state
    try:
        action = ACTION.validate_python(proposal)
    except ValidationError:
        result = {"status": "invalid_output", "reason": "Action schema validation failed"}
    else:
        state, outcome = transition(state, action)
        result = outcome.model_dump()
    return {
        "schema_version": 1, "run_id": run_id, "decision_id": decision,
        "agent_id": "agent_1", "context": context,
        "proposal": proposal, "result": result,
        "state_before": before.model_dump(), "state_after": state.model_dump(),
        "model_calls": 0, "inference_cost_microdollars": 0,
    }
