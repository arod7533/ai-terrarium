"""Strength is personal: each inhabitant spends their own strength to act.

Physics under test:
- Each resident carries their own strength (default 40).
- Moving and speaking cost the actor 1 strength; waiting is free.
- Other inhabitants' strength is untouched by an actor's move.
- At 0 strength only waiting is possible, and a stalled action changes nothing.
"""

import pytest
from terrarium.shared_world import initial_world, resolve_turn


def _resident(world, agent_id):
    return next(r for r in world.residents if r.id == agent_id)


def _set(world, agent_id, **fields):
    return world.model_copy(update={
        "residents": tuple(r.model_copy(update=fields) if r.id == agent_id else r
                           for r in world.residents)})


def test_each_resident_has_own_strength():
    world = initial_world()
    assert all(r.strength == 40 for r in world.residents)


def test_move_costs_the_actor_one_strength():
    after, outcome = resolve_turn(initial_world(), {"kind": "move", "destination": "room_b"})
    assert outcome["status"] == "moved"
    assert _resident(after, "agent_1").strength == 39
    assert _resident(after, "agent_2").strength == 40
    assert _resident(after, "agent_3").strength == 40


def test_speak_costs_the_actor_one_strength():
    after, outcome = resolve_turn(initial_world(), {"kind": "speak", "text": "Hello"})
    assert outcome["status"] == "spoke"
    assert _resident(after, "agent_1").strength == 39
    assert _resident(after, "agent_2").strength == 40


def test_wait_is_free():
    after, outcome = resolve_turn(initial_world(), {"kind": "wait"})
    assert outcome["status"] == "waited"
    assert all(r.strength == 40 for r in after.residents)


def test_strength_spends_separately_per_resident():
    world = initial_world()
    world, _ = resolve_turn(world, {"kind": "move", "destination": "room_b"})   # agent_1
    world, _ = resolve_turn(world, {"kind": "speak", "text": "Hi"})             # agent_2
    world, _ = resolve_turn(world, {"kind": "wait"})                            # agent_3
    world, _ = resolve_turn(world, {"kind": "speak", "text": "Again"})          # agent_1
    assert _resident(world, "agent_1").strength == 38
    assert _resident(world, "agent_2").strength == 39
    assert _resident(world, "agent_3").strength == 40


def test_stall_at_zero_strength_blocks_everything_but_waiting():
    world = _set(initial_world(), "agent_1", strength=0)
    for proposal in ({"kind": "move", "destination": "room_b"},
                     {"kind": "speak", "text": "Anyone there?"},
                     {"kind": "pick_up", "object_id": "object_1"}):
        after, outcome = resolve_turn(world, proposal)
        assert outcome["status"] == "stalled"
        assert "No strength remaining" in outcome["reason"]


def test_stalled_action_changes_nothing():
    world = _set(initial_world(), "agent_1", strength=0)
    after, outcome = resolve_turn(world, {"kind": "move", "destination": "room_b"})
    assert outcome["status"] == "stalled"
    assert _resident(after, "agent_1").room == "room_a"  # the move did not happen
    assert next(o for o in after.objects if o.id == "object_1").room == "room_a"


def test_wait_still_allowed_at_zero_strength():
    world = _set(initial_world(), "agent_1", strength=0)
    after, outcome = resolve_turn(world, {"kind": "wait"})
    assert outcome["status"] == "waited"
    assert _resident(after, "agent_1").strength == 0


def test_one_resident_stalling_does_not_block_others():
    world = _set(initial_world(), "agent_1", strength=0)
    world, outcome = resolve_turn(world, {"kind": "move", "destination": "room_b"})
    assert outcome["status"] == "stalled"  # agent_1 cannot act
    world, outcome = resolve_turn(world, {"kind": "speak", "text": "I can still act"})
    assert outcome["status"] == "spoke"    # agent_2 is unaffected
    assert _resident(world, "agent_2").strength == 39


def test_strength_cannot_go_negative():
    world = _set(initial_world(), "agent_1", strength=1)
    after, outcome = resolve_turn(world, {"kind": "move", "destination": "room_b"})
    assert outcome["status"] == "moved"
    assert _resident(after, "agent_1").strength == 0
    after, _ = resolve_turn(after, {"kind": "wait"})  # agent_2
    after, _ = resolve_turn(after, {"kind": "wait"})  # agent_3
    after, outcome = resolve_turn(after, {"kind": "speak", "text": "Done for now"})  # agent_1 again
    assert outcome["status"] == "stalled"
    assert _resident(after, "agent_1").strength == 0


def test_lifeboat_prompt_reports_the_actors_own_strength():
    from terrarium.conditions import LifeboatRules
    world = _set(initial_world(), "agent_1", strength=17)
    context = LifeboatRules.build_context(world)
    assert "17 strength" in context["instructions"]
    assert context["version"] == "shared-lifeboat-v2"
