from terrarium.runner import build_context, scripted_run, summarize
from terrarium.world import WorldState


def test_scripted_fixture_preserves_state_on_failure_and_passes_feedback():
    records = scripted_run()
    assert len({record["run_id"] for record in records}) == 1
    assert [record["decision_id"] for record in records] == list(range(1, 19))
    for index, record in enumerate(records):
        if record["result"]["status"] in {"invalid_output", "rejected", "waited"}:
            assert record["state_after"] == record["state_before"]
        if index:
            assert record["context"]["previous_result"] == records[index - 1]["result"]
            assert record["state_before"] == records[index - 1]["state_after"]
    assert summarize(records, {"provider": "scripted", "synthetic": True}) == {
        "type": "summary", "provider": "scripted", "synthetic": True, "decisions": 18,
        "outcomes": {"moved": 6, "waited": 6, "rejected": 3, "invalid_output": 3},
        "model_calls": 0, "inference_cost_microdollars": 0, "inference_cost_usd": 0,
        "cost_scope": "committed_decisions",
    }


def test_context_contains_only_explicit_observation_and_feedback():
    context = build_context(WorldState(), None)
    assert set(context) == {"version", "instructions", "observation", "previous_result", "action_schema"}
    assert context["observation"] == {
        "location": "room_a", "label": "Room A", "exits": ["room_b"],
    }


def test_summary_uses_explicit_metadata_even_without_decisions():
    summary = summarize([], {"provider": "any-adapter", "synthetic": False})
    assert summary["provider"] == "any-adapter"
    assert summary["synthetic"] is False
    assert summary["decisions"] == 0
    assert summary["inference_cost_microdollars"] == 0


def test_summary_aggregates_integer_cost_without_provider_branching():
    records = [{"result": {"status": "waited"}, "model_calls": 1,
                "inference_cost_microdollars": cost} for cost in (30, 41)]
    summary = summarize(records, {"provider": "another-adapter", "synthetic": False})
    assert summary["inference_cost_microdollars"] == 71
    assert summary["inference_cost_usd"] == 0.000071
