"""Tests for 1.0 Phase 1: Resource Layer (Energy).

Verifies:
- Energy field exists and starts at 100
- Actions cost energy (move: 1, speak: 1, wait: 0)
- Stall behavior at 0 energy
- Context includes energy information
"""

import pytest
from terrarium.shared_world import SharedWorld, Resident, Object, initial_world, resolve_turn
from terrarium.shared_world import Move, Wait, Speak


@pytest.fixture
def world_with_energy():
    """Create a world with energy for testing."""
    return initial_world(closure_at=None)


def test_energy_field_exists(world_with_energy):
    """Test that energy field exists and starts at 100."""
    assert hasattr(world_with_energy, 'energy')
    assert world_with_energy.energy == 100


def test_move_costs_energy(world_with_energy):
    """Test that move costs 1 energy."""
    initial_energy = world_with_energy.energy
    
    # Move from room_a to room_b
    after, outcome = resolve_turn(world_with_energy, {"kind": "move", "destination": "room_b"})
    
    assert after.energy == initial_energy - 1
    assert outcome["status"] == "moved"


def test_speak_costs_energy(world_with_energy):
    """Test that speak costs 1 energy."""
    initial_energy = world_with_energy.energy
    
    # Speak
    after, outcome = resolve_turn(world_with_energy, {"kind": "speak", "text": "Hello"})
    
    assert after.energy == initial_energy - 1
    assert outcome["status"] == "spoke"


def test_wait_is_free(world_with_energy):
    """Test that wait costs 0 energy."""
    initial_energy = world_with_energy.energy
    
    # Wait
    after, outcome = resolve_turn(world_with_energy, {"kind": "wait"})
    
    assert after.energy == initial_energy
    assert outcome["status"] == "waited"


def test_stall_at_zero_energy():
    """Test that agents stall at 0 energy."""
    # Create world with 0 energy
    world = initial_world(closure_at=None)
    world = world.model_copy(update={"energy": 0})
    
    # Try to move (should stall)
    after, outcome = resolve_turn(world, {"kind": "move", "destination": "room_b"})
    
    assert outcome["status"] == "stalled"
    assert "No energy remaining" in outcome["reason"]
    assert after.energy == 0


def test_wait_allowed_at_zero_energy():
    """Test that wait is still allowed at 0 energy."""
    # Create world with 0 energy
    world = initial_world(closure_at=None)
    world = world.model_copy(update={"energy": 0})
    
    # Wait (should work)
    after, outcome = resolve_turn(world, {"kind": "wait"})
    
    assert outcome["status"] == "waited"
    assert after.energy == 0


def test_energy_in_context(world_with_energy):
    """Test that the Lifeboat condition context includes energy information."""
    from terrarium.conditions import LifeboatRules

    context = LifeboatRules.build_context(world_with_energy)

    assert "energy" in context["instructions"].lower()
    assert "100" in context["instructions"]


def test_energy_decreases_over_multiple_turns(world_with_energy):
    """Test that energy decreases correctly over multiple turns."""
    current_state = world_with_energy
    
    # Turn 1: agent_1 moves (cost 1)
    current_state, _ = resolve_turn(current_state, {"kind": "move", "destination": "room_b"})
    assert current_state.energy == 99
    
    # Turn 2: agent_2 moves (cost 1) - but agent_2 is in room_a and tries to move to room_b
    current_state, _ = resolve_turn(current_state, {"kind": "move", "destination": "room_b"})
    assert current_state.energy == 98
    
    # Turn 3: agent_3 waits (cost 0)
    current_state, _ = resolve_turn(current_state, {"kind": "wait"})
    assert current_state.energy == 98
    
    # Turn 4: agent_1 speaks (cost 1)
    current_state, _ = resolve_turn(current_state, {"kind": "speak", "text": "Test"})
    assert current_state.energy == 97


def test_energy_cannot_go_negative(world_with_energy):
    """Test that energy cannot go below 0."""
    # Create world with 1 energy
    world = world_with_energy.model_copy(update={"energy": 1})
    
    # Turn 1: agent_1 moves (cost 1, should result in 0, but action still succeeds)
    after, outcome = resolve_turn(world, {"kind": "move", "destination": "room_b"})
    
    assert after.energy == 0
    assert outcome["status"] == "moved"  # Move still works, just leaves 0
    
    # Turn 2: agent_2 tries to move (should stall because energy is 0)
    # agent_2 is in room_a, tries to move to room_b (valid destination)
    after2, outcome2 = resolve_turn(after, {"kind": "move", "destination": "room_b"})
    
    assert after2.energy == 0
    assert outcome2["status"] == "stalled"