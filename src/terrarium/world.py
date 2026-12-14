"""Typed inputs and outputs for the first deterministic world exercise."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class WorldState(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    location: Literal["room_a", "room_b"] = "room_a"


class Move(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: Literal["move"] = "move"
    # A destination can be well-formed but illegal in this world.
    destination: str


class Wait(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: Literal["wait"] = "wait"


class Outcome(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Literal["moved", "waited", "rejected"]
    reason: str | None = None


def transition(state: WorldState, action: Move | Wait) -> tuple[WorldState, Outcome]:
    """Resolve one action without modifying the input or performing I/O.

    Room A and Room B connect in both directions. Moving to any other
    destination, including the current room, is rejected without mutation.
    Waiting preserves location and produces a distinct successful outcome.
    """
    if isinstance(action, Wait):
        return state, Outcome(status="waited")
    if action.destination not in {"room_a", "room_b"}:
        return state, Outcome(status="rejected", reason="Unknown destination")
    if action.destination == state.location:
        return state, Outcome(status="rejected", reason="Already at destination")
    return WorldState(location=action.destination), Outcome(status="moved")
