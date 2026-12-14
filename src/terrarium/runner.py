"""Bounded scripted decisions; JSONL output is diagnostic, not durable storage."""

import json
from collections import Counter
from typing import Annotated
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


SCRIPT = [
    {"kind": "move", "destination": "room_b"},
    {"kind": "wait"},
    {"kind": "move", "destination": "room_c"},
    {"kind": "move"},
    {"kind": "move", "destination": "room_a"},
    {"kind": "wait"},
] * 3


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
        "agent_id": "agent_1", "provider": "scripted", "context": context,
        "proposal": proposal, "result": result,
        "state_before": before.model_dump(), "state_after": state.model_dump(),
        "model_calls": 0, "inference_cost_usd": 0,
    }


def scripted_run() -> list[dict]:
    """In-memory fixture using the same resolver as the durable runner."""
    run_id = str(uuid4())
    state = WorldState()
    previous_result = None
    records = []
    for decision, proposal in enumerate(SCRIPT, start=1):
        record = resolve_decision(run_id, decision, state, previous_result, proposal)
        records.append(record)
        state = WorldState.model_validate(record["state_after"])
        previous_result = record["result"]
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
    import argparse
    from terrarium.persistence import Store

    parser = argparse.ArgumentParser(description="Scripted Terrarium runs and offline replay")
    sub = parser.add_subparsers(dest="command")
    for name in ("run", "resume", "replay"):
        command = sub.add_parser(name)
        command.add_argument("--db", required=True)
        command.add_argument("--run-id", required=True)
        if name != "replay":
            command.add_argument("--steps", type=int, default=18)
    args = parser.parse_args()
    if args.command is None:
        records = scripted_run()
    else:
        if args.command != "replay" and args.steps < 0:
            parser.error("--steps must be nonnegative")
        with Store(args.db, readonly=args.command == "replay") as store:
            if args.command == "run":
                store.create_run(args.run_id)
            if args.command != "replay":
                store.advance(args.run_id, args.steps)
            records = store.replay(args.run_id)
    for record in records:
        print(json.dumps(record))
    print(json.dumps(summarize(records)))
