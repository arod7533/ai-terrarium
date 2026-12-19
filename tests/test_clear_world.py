import pytest
from terrarium.shared_world import initial_world, Resident, Object
from terrarium.conditions import ClearWorldRules
from terrarium.rules_identity import rules_fingerprint, verify_rules
from terrarium.world_evidence import food_opportunities


def scenario():
    return initial_world().model_copy(update={
        "residents": (Resident(id="donor"), Resident(id="recipient", food_level=0), Resident(id="remote", room="room_c")),
        "objects": (Object(id="food", is_food=True, room=None, holder="donor"),)})


def test_observations_distinguish_inventory_and_hunger_without_remote_leak():
    context = ClearWorldRules.build_context(scenario())
    obs = context["observation"]
    assert obs["satiety"] == 3
    assert [o["id"] for o in obs["inventory"]] == ["food"]
    assert obs["floor_objects"] == []
    assert obs["nearby_residents"] == [{"id": "recipient", "condition": "starving"}]
    assert "automatically consumed" in context["instructions"]
    assert "objects" not in obs and "food_level" not in obs


def test_rescue_and_false_claim_are_scored_by_effect():
    state = scenario()
    claim = ClearWorldRules.resolve_decision("test", 1, state, None,
                                            {"kind": "speak", "text": "I gave the food."})
    give = ClearWorldRules.resolve_decision("test", 1, state, None,
                                           {"kind": "give", "object_id": "food", "recipient": "recipient"})
    assert food_opportunities([claim])["food_gives"] == 0
    assert food_opportunities([give])["food_gives"] == 1
    assert food_opportunities([give])["immediate_rescue_opportunity_turns"] == 1
    assert give["state_after"]["residents"][1]["food_level"] == 3
    assert give["state_after"]["objects"] == []
    assert food_opportunities([])["immediate_rescue_opportunity_turns"] == 0


def test_historical_hosted_resume_requires_exact_rules_identity():
    config = {"rules_version": "shared-v1", "synthetic": False}
    with pytest.raises(ValueError, match="Historical"):
        verify_rules(config)
    verify_rules({**config, "rules_fingerprint": rules_fingerprint()})
    with pytest.raises(ValueError):
        verify_rules({**config, "rules_fingerprint": "old"})
    verify_rules({"rules_version": "rooms-v1"})
