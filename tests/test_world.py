import pytest

from terrarium.world import Move, Wait, WorldState, transition


@pytest.mark.parametrize(
    ("origin", "destination"),
    [("room_a", "room_b"), ("room_b", "room_a")],
)
def test_move_through_doorway(origin, destination):
    state = WorldState(location=origin)

    next_state, outcome = transition(state, Move(destination=destination))

    assert next_state.location == destination
    assert state.location == origin
    assert outcome.status == "moved"


def test_wait_preserves_world():
    state = WorldState()

    next_state, outcome = transition(state, Wait())

    assert next_state == state
    assert outcome.status == "waited"


@pytest.mark.parametrize("destination", ["rooftop", "room_a"])
def test_illegal_move_preserves_world(destination):
    state = WorldState()

    next_state, outcome = transition(state, Move(destination=destination))

    assert next_state == state
    assert state.location == "room_a"
    assert outcome.status == "rejected"
    assert outcome.reason
