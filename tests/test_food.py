"""Tests for 1.0 Phase 1: Food survival pressure mechanic."""

import pytest
from terrarium.shared_world import SharedWorld, Resident, Object, initial_world, resolve_turn, observe


def test_food_starts_at_ten():
    """Food starts at 10 units."""
    world = initial_world()
    assert world.food == 10


def test_food_depletes_every_ten_decisions():
    """Food depletes by 1 every 10 decisions."""
    world = initial_world()
    assert world.food == 10
    
    # Run 10 turns (wait to avoid strength deduction)
    for _ in range(10):
        world, _ = resolve_turn(world, {"kind": "wait"})
    
    # Food should have depleted by 1
    assert world.food == 9


def test_food_depletes_at_twenty_decisions():
    """Food depletes again at 20 decisions."""
    world = initial_world()
    
    # Run 20 turns
    for _ in range(20):
        world, _ = resolve_turn(world, {"kind": "wait"})
    
    # Food should have depleted by 2
    assert world.food == 8


def test_food_reaches_zero_after_100_decisions():
    """Food reaches 0 after 100 decisions (10 depletions)."""
    world = initial_world()
    
    # Run 100 turns
    for _ in range(100):
        world, _ = resolve_turn(world, {"kind": "wait"})
    
    # Food should be 0
    assert world.food == 0


def test_food_shows_in_observation():
    """Food level is visible in observation."""
    world = initial_world()
    obs = observe(world)
    assert "food" in obs
    assert obs["food"] == 10


def test_food_decreases_in_observation():
    """Food level updates in observation after depletion."""
    world = initial_world()
    
    # Run 10 turns
    for _ in range(10):
        world, _ = resolve_turn(world, {"kind": "wait"})
    
    obs = observe(world)
    assert obs["food"] == 9