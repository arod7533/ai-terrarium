"""0.2 foundations: actual scheduling, ownership and observation invariants."""

import pytest
from pydantic import ValidationError

from terrarium.shared_world import Object, SharedWorld, initial_world, observe, resolve_turn


def step(state, **action):
    return resolve_turn(state, action)


def test_round_robin_and_exclusive_pickup_then_transfer():
    original = initial_world()
    world, first = step(original, kind="pick_up", object_id="object_1")
    world, second = step(world, kind="pick_up", object_id="object_1")
    world, third = step(world, kind="wait")
    world, fourth = step(world, kind="give", object_id="object_1", recipient="agent_2")
    assert [r["agent_id"] for r in (first, second, third, fourth)] == [
        "agent_1", "agent_2", "agent_3", "agent_1"]
    assert [r["status"] for r in (first, second, third, fourth)] == [
        "picked_up", "rejected", "waited", "given"]
    assert world.objects[0].holder == "agent_2"
    assert len(world.objects) == len({o.id for o in world.objects}) == 18  # 6 objects + 12 food
    assert original.objects[0].room == "room_a"
    assert original.cursor == 0
    world, dropped = step(world, kind="drop", object_id="object_1")
    assert dropped["status"] == "dropped"
    assert world.objects[0] == original.objects[0]


def test_local_observation_and_no_remote_transfer():
    world, _ = step(initial_world(), kind="pick_up", object_id="object_1")
    world, _ = step(world, kind="move", destination="room_b")
    world, _ = step(world, kind="wait")
    before = world
    world, result = step(world, kind="give", object_id="object_1", recipient="agent_2")
    assert result["status"] == "rejected"
    assert world.objects == before.objects
    assert observe(world) == {"agent_id": "agent_2", "location": "room_b",
                              "exits": ["room_a", "room_c"],
                              "residents": ["agent_2"],
                              "objects": [{"id": f"food_{n}", "room": "room_b", "holder": None, "is_food": True}
                                          for n in (5, 6, 7)],
                              "food_level": 3}
    restored = SharedWorld.model_validate_json(world.model_dump_json())
    assert restored == world
    assert restored.actor.id == "agent_2"


@pytest.mark.parametrize("action,status", [
    ({"kind": "move", "destination": "room_c"}, "rejected"),
    ({"kind": "drop", "object_id": "object_1"}, "rejected"),
    ({"kind": "give", "object_id": "object_1", "recipient": "agent_2"}, "rejected"),
    ({"kind": "pick_up", "object_id": "invented"}, "rejected"),
    ({"kind": "wait", "invented": True}, "invalid_output"),
])
def test_failure_preserves_physics_and_advances_scheduler_once(action, status):
    before = initial_world()
    after, result = resolve_turn(before, action)
    assert result["status"] == status
    assert after.residents == before.residents
    assert after.objects == before.objects
    assert after.cursor == 1
    assert after.actor.id == "agent_2"


def test_invalid_ownership_cannot_enter_world():
    with pytest.raises(ValidationError):
        Object(id="object_1", room="room_a", holder="agent_1")
    with pytest.raises(ValidationError):
        SharedWorld(residents=initial_world().residents,
                    objects=(Object(id="object_1", room=None, holder="unknown"),))


def test_eighteen_turn_schedule_and_carried_object_follow_actor():
    world, _ = step(initial_world(), kind="pick_up", object_id="object_1")
    actors = ["agent_1"]
    for _ in range(2):
        world, result = step(world, kind="wait")
        actors.append(result["agent_id"])
    world, result = step(world, kind="move", destination="room_b")
    actors.append(result["agent_id"])
    assert world.objects[0].holder == "agent_1"
    assert "object_1" not in [o["id"] for o in observe(world)["objects"]]
    for _ in range(14):
        world, result = step(world, kind="wait")
        actors.append(result["agent_id"])
    assert actors == ["agent_1", "agent_2", "agent_3"] * 6
    assert world.cursor == 18
    observation = observe(world)
    assert observation["location"] == "room_b"
    assert observation["food_level"] == 2  # one hunger tick passed at turn 10
    assert observation["objects"] == ([{"id": "object_1", "room": None, "holder": "agent_1", "is_food": False}]
                                      + [{"id": f"food_{n}", "room": "room_b", "holder": None, "is_food": True}
                                         for n in (5, 6, 7)])
