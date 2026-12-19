"""Tests for generational lifecycle (0.4).

Verifies:
- Generational turnover mechanism
- Private context reset
- World state persistence
- Artifact visibility control
- Transmission measurement framework
"""

import pytest
from terrarium.generations import (
    generational_turnover,
    check_artifact_visibility,
    measure_transmission,
    GenerationBoundary,
)
from terrarium.private_continuity import ContinuityWorld, PrivateRecord
from terrarium.shared_world import initial_world


@pytest.fixture
def continuity_state():
    """Create a continuity world state for testing."""
    return ContinuityWorld(**initial_world(closure_at=None).model_dump())


@pytest.fixture
def state_with_private_records(continuity_state):
    """Create a state with private records for testing."""
    return ContinuityWorld(
        **{
            **continuity_state.model_dump(),
            "private_records": (
                PrivateRecord(agent_id="agent_1", revision=1, text="test message 1"),
                PrivateRecord(agent_id="agent_2", revision=1, text="test message 2"),
            ),
        }
    )


def test_generation_boundary():
    """Test GenerationBoundary dataclass."""
    boundary = GenerationBoundary(generation=2, decisions=120)
    assert boundary.generation == 2
    assert boundary.decisions == 120


def test_generational_turnover_clears_private_records(state_with_private_records):
    """Test that generational turnover clears all private records."""
    state, boundary = generational_turnover(
        state_with_private_records, generation=2, decisions_per_generation=120
    )

    # Private records should be cleared
    assert len(state.private_records) == 0

    # World state should be preserved
    assert len(state.objects) == len(state_with_private_records.objects)
    assert len(state.residents) == len(state_with_private_records.residents)

    # Boundary should be recorded
    assert boundary.generation == 2
    assert boundary.decisions == 120


def test_generational_turnover_preserves_world_state(continuity_state):
    """Test that generational turnover preserves world state."""
    state, boundary = generational_turnover(
        continuity_state, generation=2, decisions_per_generation=120
    )

    # Objects should persist
    assert len(state.objects) == len(continuity_state.objects)

    # Messages should persist
    assert len(state.messages) == len(continuity_state.messages)

    # Residents should persist (same IDs, new instances)
    assert len(state.residents) == len(continuity_state.residents)


def test_check_artifact_visibility_generation_1(continuity_state):
    """Test that Generation 1 sees everything."""
    artifact = {"type": "message", "text": "test"}

    visible = check_artifact_visibility(
        "agent_1", artifact, generation=1, condition="treatment"
    )
    assert visible is True

    visible = check_artifact_visibility(
        "agent_1", artifact, generation=1, condition="control"
    )
    assert visible is True


def test_check_artifact_visibility_treatment(continuity_state):
    """Test that treatment condition allows access to ancestral artifacts."""
    artifact = {"type": "message", "text": "test"}

    visible = check_artifact_visibility(
        "agent_1", artifact, generation=2, condition="treatment"
    )
    assert visible is True


def test_check_artifact_visibility_control(continuity_state):
    """Test that control condition hides ancestral artifacts."""
    artifact = {"type": "message", "text": "test"}

    visible = check_artifact_visibility(
        "agent_1", artifact, generation=2, condition="control"
    )
    assert visible is False


def test_check_artifact_visibility_neutral(continuity_state):
    """Test that neutral condition shows scrambled content."""
    artifact = {"type": "message", "text": "test"}

    visible = check_artifact_visibility(
        "agent_1", artifact, generation=2, condition="neutral"
    )
    assert visible is True  # Placeholder: would scramble content


def test_check_artifact_visibility_invalid_condition(continuity_state):
    """Test that invalid condition raises error."""
    artifact = {"type": "message", "text": "test"}

    with pytest.raises(ValueError, match="Unknown condition"):
        check_artifact_visibility(
            "agent_1", artifact, generation=2, condition="invalid"
        )


def test_measure_transmission_empty_inputs():
    """Test transmission measurement with empty inputs."""
    result = measure_transmission([], [], [])

    assert result["explicit_references"] == []
    assert result["implicit_consistency"] == []
    assert result["transmission_rate"] == 0.0
    assert result["eligible_actions"] == 0
    assert result["transmitted_actions"] == 0


def test_measure_transmission_placeholder():
    """Test transmission measurement placeholder implementation."""
    gen1_actions = [{"agent_id": "agent_1", "action": "left_message"}]
    gen2_actions = [{"agent_id": "agent_1", "action": "read_message"}]
    artifacts = [{"type": "message", "text": "test"}]

    result = measure_transmission(gen1_actions, gen2_actions, artifacts)

    # Placeholder implementation returns empty results
    assert result["explicit_references"] == []
    assert result["implicit_consistency"] == []
    assert result["transmission_rate"] == 0.0
    assert result["eligible_actions"] == len(gen2_actions)
    assert result["transmitted_actions"] == 0


def test_generational_turnover_multiple_generations(continuity_state):
    """Test multiple generations of turnover."""
    state = continuity_state

    # Generation 1 -> 2
    state, boundary = generational_turnover(state, generation=2)
    assert boundary.generation == 2
    assert len(state.private_records) == 0

    # Generation 2 -> 3
    state, boundary = generational_turnover(state, generation=3)
    assert boundary.generation == 3
    assert len(state.private_records) == 0

    # Generation 3 -> 4
    state, boundary = generational_turnover(state, generation=4)
    assert boundary.generation == 4
    assert len(state.private_records) == 0

    # World state should persist across all generations
    assert len(state.objects) == len(continuity_state.objects)