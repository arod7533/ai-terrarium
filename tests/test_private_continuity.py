import pytest
from pydantic import ValidationError
from terrarium import shared_world
from terrarium.private_continuity import ContinuityWorld, ContinuityRules, PrivateRecord


def initial():
    return ContinuityWorld.model_validate(shared_world.initial_world().model_dump())


def step(state, proposal):
    record = ContinuityRules.resolve_decision("offline", state.cursor + 1, state, None, proposal)
    return ContinuityWorld.model_validate(record["state_after"]), record


def test_private_revision_isolation_restart_and_clear():
    state, record = step(initial(), {"kind": "update_private_record", "text": "Ask about the stone"})
    assert record["result"]["status"] == "private_record_updated"
    assert not state.events
    assert ContinuityRules.build_context(state)["private_record"] is None
    state = ContinuityWorld.model_validate_json(state.model_dump_json())
    for _ in range(2):
        state, _ = step(state, {"kind": "wait"})
    assert ContinuityRules.build_context(state)["private_record"]["text"] == "Ask about the stone"
    state, record = step(state, {"kind": "update_private_record", "text": ""})
    assert state.private_records[0].revision == 2
    assert record["state_before"]["private_records"][0]["text"] == "Ask about the stone"


def test_invalid_update_preserves_memory_and_ownership():
    state = initial()
    for proposal in ({"kind": "update_private_record", "text": "x" * 2001},
                     {"kind": "update_private_record", "text": "x", "agent_id": "agent_2"}):
        after, record = step(state, proposal)
        assert record["result"]["status"] == "invalid_output"
        assert after.cursor == 1 and not after.private_records
    with pytest.raises(ValidationError):
        state.model_validate({**state.model_dump(), "private_records": [
            PrivateRecord(agent_id="stranger", revision=1, text="x").model_dump()]})


def test_sqlite_restart_atomic_commit_and_readonly_replay(tmp_path):
    from terrarium.fixtures import SharedFixtureProvider
    from terrarium.persistence import Store
    from terrarium.provider_loop import create_provider_run, advance_provider_run
    from terrarium.providers.base import ProviderResult

    class OfflineContinuity(SharedFixtureProvider):
        def __init__(self):
            super().__init__()
            self.profile.update(context_version="shared-continuity-v1",
                                initial_state=initial().model_dump(mode="json"))

        def __call__(self, request):
            self.calls += 1
            proposal = ({"kind": "update_private_record", "text": "Remember the stone"}
                        if request["decision_id"] == 1 else {"kind": "wait"})
            return ProviderResult(proposal, 30, {"input_tokens": 10, "output_tokens": 4}, "offline")

    path = tmp_path / "continuity.sqlite"
    provider = OfflineContinuity()
    with Store(path) as store:
        create_provider_run(store, "continuity", provider, "synthetic-continuity", 10000, 1000)
        advance_provider_run(store, "continuity", provider, steps=1)
    with Store(path) as store:
        advance_provider_run(store, "continuity", provider, steps=3)
        records = store.replay("continuity")
        assert records[3]["context"]["private_record"]["text"] == "Remember the stone"
        assert records[1]["context"]["private_record"] is None
    calls = provider.calls
    with Store(path, readonly=True) as store:
        assert store.replay("continuity") == records
    assert provider.calls == calls


def test_assigned_diagnostic_has_no_marker_leak_on_readback():
    from terrarium.private_continuity import MemoryDiagnosticRules
    state = initial()
    assert "diagnostic-seed-cedar-17" in MemoryDiagnosticRules.build_context(state)["instructions"]
    for proposal in ({"kind": "update_private_record", "text": "diagnostic-seed-cedar-17"},
                     {"kind": "wait"}, {"kind": "wait"}):
        record = MemoryDiagnosticRules.resolve_decision("diagnostic", state.cursor + 1, state, None, proposal)
        state = ContinuityWorld.model_validate(record["state_after"])
    context = MemoryDiagnosticRules.build_context(state)
    assert context["version"] == "shared-memory-diagnostic-v1"
    import json
    without_memory = {k: v for k, v in context.items() if k != "private_record"}
    assert "diagnostic-seed-cedar-17" not in json.dumps(without_memory)
    assert context["private_record"]["text"] == "diagnostic-seed-cedar-17"
