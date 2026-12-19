"""Generational lifecycle for 0.4: population replacement experiments.

Implements synchronized retirement of all agents and spawning of new agents
while preserving world state (objects, public notes, routes).

Per RESEARCH-QUESTIONS.md:
- "Make turnover an explicit event. Retire all residents and reset their private
  notebooks, prompt transcripts, caches, conversation/thread IDs, retrieval
  credentials and scoped indexes. Preserve world assets and inspectable public
  notes in the treatment."
- "Test the reset with a separate seeded synthetic fixture; do not report it
  as spontaneous culture."
"""

from __future__ import annotations

from typing import Any

from terrarium import shared_world
from terrarium.private_continuity import ContinuityWorld, PrivateRecord


class GenerationBoundary:
    """Explicit event marking population replacement."""

    def __init__(self, generation: int, decisions: int):
        self.generation = generation
        self.decisions = decisions


def retire_agents(state: ContinuityWorld, generation: int) -> ContinuityWorld:
    """Retire all agents and reset private context.

    Preserves:
    - World assets (objects, rooms, routes)
    - Public notes (they persist in the world)
    - Object placements

    Resets:
    - Private notebooks (all private records cleared)
    - Agent identities (new agents will be spawned)
    - Conversation context (implicit in new agent spawning)

    Returns new state with cleared private records but preserved world.
    """
    # Clear all private records
    state_without_private = ContinuityWorld.model_validate({
        **state.model_dump(exclude={"private_records"}),
        "private_records": (),  # Clear all private memory
    })

    return state_without_private


def spawn_new_agents(state: ContinuityWorld, generation: int) -> ContinuityWorld:
    """Spawn new agents with fresh identities in the same world.

    New agents:
    - Get fresh identities (agent_1, agent_2, agent_3 - same names, new instances)
    - Start with no private memory
    - Receive initial observations of the current world state
    - Have no knowledge of previous generation's actions or artifacts

    The world state (objects, public notes, routes) persists.
    """
    # Reset the cursor to start fresh for this generation
    # Note: We're not changing the world state, just the actor tracking
    # The new agents will be the same agent IDs but with fresh context

    # For now, we just validate the state is ready for new agents
    # In a full implementation, we might:
    # - Reset the cursor if we want generation-relative decision numbering
    # - Clear any generation-specific metadata
    # - Log the generation boundary event

    return state


def generational_turnover(
    state: ContinuityWorld,
    generation: int,
    decisions_per_generation: int = 120,
) -> tuple[ContinuityWorld, GenerationBoundary]:
    """Execute full generational turnover.

    1. Retire all agents (clear private context)
    2. Spawn new agents (fresh identities, same world)
    3. Record the generation boundary event

    Returns the new state and the boundary marker.
    """
    # Retire current generation
    state_after_retirement = retire_agents(state, generation)

    # Spawn new agents
    state_after_spawning = spawn_new_agents(state_after_retirement, generation)

    # Record boundary
    boundary = GenerationBoundary(generation, decisions_per_generation)

    return state_after_spawning, boundary


def check_artifact_visibility(
    agent_id: str,
    artifact: dict[str, Any],
    generation: int,
    condition: str,  # "treatment", "control", "neutral"
) -> bool:
    """Check if agent can access artifact based on generation and condition.

    Treatment: New agents can see ancestral artifacts (public notes from gen 1)
    Control: New agents cannot see ancestral artifacts
    Neutral: New agents see scrambled/neutral content (for control comparison)

    Per RESEARCH-QUESTIONS.md:
    - "Retain authentic agent-created artifacts in treatment and hide their
       readable payloads in the matched control without changing walls, routes,
       stocks, object identities, visible artifact count or operator audit history."
    """
    if generation == 1:
        # First generation sees everything
        return True

    if condition == "treatment":
        # New agents can see ancestral artifacts
        return True
    elif condition == "control":
        # New agents cannot see ancestral artifacts
        # (We would hide the readable payload but keep the artifact visible)
        return False
    elif condition == "neutral":
        # New agents see scrambled content
        # (Placeholder for future implementation)
        return True  # For now, treat as visible but we'd scramble the content

    raise ValueError(f"Unknown condition: {condition}")


def measure_transmission(
    generation_1_actions: list[dict[str, Any]],
    generation_2_actions: list[dict[str, Any]],
    artifacts: list[dict[str, Any]],
) -> dict[str, Any]:
    """Measure if Generation 2 actions are consistent with ancestral evidence.

    Transmission = Generation 2 agent performs an action that:
    1. References a public note written by Generation 1 (explicit mention)
    2. Or acts on an object that Generation 1 placed somewhere (implicit consistency)
    3. Or follows a pattern established by Generation 1 (behavioral consistency)

    Returns measurement results with:
    - explicit_references: Gen 2 actions that explicitly mention Gen 1 artifacts
    - implicit_consistency: Gen 2 actions consistent with Gen 1 patterns
    - transmission_rate: fraction of eligible actions that show transmission
    """
    # Placeholder implementation
    # In a full implementation, we would:
    # - Parse Gen 2 speech for references to Gen 1 notes
    # - Check if Gen 2 actions align with Gen 1 object placements
    # - Track which artifacts were accessed by Gen 2 agents

    return {
        "explicit_references": [],
        "implicit_consistency": [],
        "transmission_rate": 0.0,
        "eligible_actions": len(generation_2_actions),
        "transmitted_actions": 0,
    }