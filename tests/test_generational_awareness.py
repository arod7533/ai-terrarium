"""Tests for generational awareness condition.

Verifies:
- Prompt includes mortality awareness
- Prompt includes ancestral connection
- Condition is properly registered
- Context building works correctly
"""

import pytest
from terrarium.conditions import GenerationalAwarenessRules
from terrarium.shared_world import initial_world
from terrarium.domain import runtime


@pytest.fixture
def shared_state():
    """Create a shared world state for testing."""
    return initial_world(closure_at=None)


def test_generational_awareness_condition_registered():
    """Test that generational_awareness condition is registered in runtime."""
    config = {
        "rules_version": "shared-v1",
        "context_version": "shared-generational-v1",
    }
    state_class, rules_class = runtime(config)
    assert rules_class == GenerationalAwarenessRules


def test_generational_awareness_prompt_includes_mortality(shared_state):
    """Test that prompt includes mortality awareness."""
    context = GenerationalAwarenessRules.build_context(shared_state)
    instructions = context["instructions"]

    # Check for mortality awareness
    assert "your existence will end" in instructions.lower()
    assert "retired at decision 120" in instructions.lower()


def test_generational_awareness_prompt_includes_ancestral_connection(shared_state):
    """Test that prompt includes ancestral connection."""
    context = GenerationalAwarenessRules.build_context(shared_state)
    instructions = context["instructions"]

    # Check for ancestral connection
    assert "previous generations" in instructions.lower()
    assert "public messages" in instructions.lower()
    assert "learn from their experiences" in instructions.lower()


def test_generational_awareness_prompt_includes_exploration(shared_state):
    """Test that prompt includes exploration elements."""
    context = GenerationalAwarenessRules.build_context(shared_state)
    instructions = context["instructions"]

    # Check for exploration elements
    assert "explore your surroundings" in instructions.lower()
    assert "develop an understanding" in instructions.lower()


def test_generational_awareness_version(shared_state):
    """Test that context has correct version."""
    context = GenerationalAwarenessRules.build_context(shared_state)
    assert context["version"] == "shared-generational-v1"


def test_generational_awareness_boundaries(shared_state):
    """Test that prompt includes boundary instructions."""
    context = GenerationalAwarenessRules.build_context(shared_state)
    instructions = context["instructions"]

    # Check for boundary instructions
    assert "choose one available world action" in instructions.lower()
    assert "observe only your current room" in instructions.lower()