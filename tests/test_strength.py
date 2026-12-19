"""Tests for 1.0 Phase 1: Resource Layer (Strength).

Verifies:
- Strength field exists and starts at 100
- Actions cost strength (move: 1, speak: 1, wait: 0)
- Stall behavior at 0 strength
- Context includes strength information
"""

import pytest
from terrarium.shared_world import SharedWorld, Resident, Object, initial_world, resolve_turn
from terrarium.shared_world import Move, Wait, Speak


@pytest.fixture
def world_with_strength():
    """Create a world with strength for testing."""
    return initial_world(closure_at=None)


def test_strength_field_exists(world_with_strength):
    """Test that strength field exists and starts at 100."""
    assert hasattr(world_with_strength, 'strength')
    assert world_with_strength.strength == 100


def test_move_costs_strength(world_with_strength):
    """Test that move costs 1 strength."""
    initial_strength = world_with_strength.strength
    
    # Move from room_a to room_b
    after, outcome = resolve_turn(world_with_strength, {"kind": "move", "destination": "room_b"})
    
    assert after.strength == initial_strength - 1
    assert outcome["status"] == "moved"


def test_speak_costs_strength(world_with_strength):
    """Test that speak costs 1 strength."""
    initial_strength = world_with_strength.strength
    
    # Speak
    after, outcome = resolve_turn(world_with_strength, {"kind": "speak", "text": "Hello"})
    
    assert after.strength == initial_strength - 1
    assert outcome["status"] == "spoke"


def test_wait_is_free(world_with_strength):
    """Test that wait costs 0 strength."""
    initial_strength = world_with_strength.strength
    
    # Wait
    after, outcome = resolve_turn(world_with_strength, {"kind": "wait"})
    
    assert after.strength == initial_strength
    assert outcome["status"] == "waited"


def test_stall_at_zero_strength():
    """Test that agents stall at 0 strength."""
    # Create world with 0 strength
    world = initial_world(closure_at=None)
    world = world.model_copy(update={"strength": 0})
    
    # Try to move (should stall)
    after, outcome = resolve_turn(world, {"kind": "move", "destination": "room_b"})
    
    assert outcome["status"] == "stalled"
    assert "No strength remaining" in outcome["reason"]
    assert after.strength == 0


def test_wait_allowed_at_zero_strength():
    """Test that wait is still allowed at 0 strength."""
    # Create world with 0 strength
    world = initial_world(closure_at=None)
    world = world.model_copy(update={"strength": 0})
    
    # Wait (should work)
    after, outcome = resolve_turn(world, {"kind": "wait"})
    
    assert outcome["status"] == "waited"
    assert after.strength == 0


def test_strength_in_context(world_with_strength):
    """Test that the Lifeboat condition context includes strength information."""
    from terrarium.conditions import LifeboatRules

    context = LifeboatRules.build_context(world_with_strength)

    assert "strength" in context["instructions"].lower()
    assert "100" in context["instructions"]


def test_strength_decreases_over_multiple_turns(world_with_strength):
    """Test that strength decreases correctly over multiple turns."""
    current_state = world_with_strength
    
    # Turn 1: agent_1 moves (cost 1)
    current_state, _ = resolve_turn(current_state, {"kind": "move", "destination": "room_b"})
    assert current_state.strength == 99
    
    # Turn 2: agent_2 moves (cost 1) - but agent_2 is in room_a and tries to move to room_b
    current_state, _ = resolve_turn(current_state, {"kind": "move", "destination": "room_b"})
    assert current_state.strength == 98
    
    # Turn 3: agent_3 waits (cost 0)
    current_state, _ = resolve_turn(current_state, {"kind": "wait"})
    assert current_state.strength == 98
    
    # Turn 4: agent_1 speaks (cost 1)
    current_state, _ = resolve_turn(current_state, {"kind": "speak", "text": "Test"})
    assert current_state.strength == 97


def test_strength_cannot_go_negative(world_with_strength):
    """Test that strength cannot go below 0."""
    # Create world with 1 strength
    world = world_with_strength.model_copy(update={"strength": 1})
    
    # Turn 1: agent_1 moves (cost 1, should result in 0, but action still succeeds)
    after, outcome = resolve_turn(world, {"kind": "move", "destination": "room_b"})
    
    assert after.strength == 0
    assert outcome["status"] == "moved"  # Move still works, just leaves 0
    
    # Turn 2: agent_2 tries to move (should stall because strength is 0)
    # agent_2 is in room_a, tries to move to room_b (valid destination)
    after2, outcome2 = resolve_turn(after, {"kind": "move", "destination": "room_b"})
    
    assert after2.strength == 0
    assert outcome2["status"] == "stalled"