"""Tests for memory comparison conditions.

Verifies that:
- memory_on and memory_off conditions are distinct
- memory_off does not include update_private_record tool
- memory_on includes private record in context
- Both conditions use identical world state and prompts (except memory)
"""

import pytest
from terrarium.conditions import MemoryOnRules, MemoryOffRules, ExplorationRules
from terrarium.shared_world import SharedWorld, initial_world
from terrarium.private_continuity import ContinuityWorld


@pytest.fixture
def shared_state():
    """Create a minimal shared world state for testing."""
    return initial_world(closure_at=None)


@pytest.fixture
def continuity_state():
    """Create a continuity world state for memory_on testing."""
    return ContinuityWorld(**initial_world(closure_at=None).model_dump())


def test_memory_off_excludes_private_record(shared_state):
    """Verify memory_off condition does not include private record."""
    context = MemoryOffRules.build_context(shared_state)

    assert context["version"] == "shared-memory-off-v1"
    assert "private_record" not in context
    # Should not have update_private_record in action schema
    action_kinds = [schema.get("properties", {}).get("kind", {}).get("const")
                    for schema in context.get("action_schema", {}).get("oneOf", [])]
    assert "update_private_record" not in action_kinds


def test_memory_on_includes_private_record(continuity_state):
    """Verify memory_on condition includes private record."""
    context = MemoryOnRules.build_context(continuity_state)

    assert context["version"] == "shared-memory-on-v1"
    assert "private_record" in context
    # Should have update_private_record in action schema
    action_kinds = [schema.get("properties", {}).get("kind", {}).get("const")
                    for schema in context.get("action_schema", {}).get("oneOf", [])]
    assert "update_private_record" in action_kinds


def test_memory_conditions_use_exploration_prompts(shared_state, continuity_state):
    """Verify both memory conditions use exploration-style prompts."""
    exploration_context = ExplorationRules.build_context(shared_state)
    memory_on_context = MemoryOnRules.build_context(continuity_state)
    memory_off_context = MemoryOffRules.build_context(shared_state)

    # Base instructions should be similar (exploration)
    assert "Explore your surroundings" in memory_on_context["instructions"]
    assert "Explore your surroundings" in memory_off_context["instructions"]

    # memory_on adds memory-specific instructions
    assert "private record" in memory_on_context["instructions"].lower()
    # memory_off does not
    assert "private record" not in memory_off_context["instructions"].lower()


def test_memory_conditions_same_world(shared_state, continuity_state):
    """Verify both conditions use identical world state."""
    memory_on_context = MemoryOnRules.build_context(continuity_state)
    memory_off_context = MemoryOffRules.build_context(shared_state)

    # Observation should be identical (same world state, ignoring private records)
    on_obs = {k: v for k, v in memory_on_context["observation"].items() if k != "private_records"}
    off_obs = {k: v for k, v in memory_off_context["observation"].items() if k != "private_records"}
    assert on_obs == off_obs