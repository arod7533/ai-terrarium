import json
import os
import subprocess
import sys
from copy import deepcopy
from pathlib import Path

import httpx
import pytest

from terrarium.fixtures import SharedFixtureProvider
from terrarium.inference import InferenceLedger, Paused
from terrarium.measurements import measure
from terrarium.persistence import Store
from terrarium.provider_loop import advance_provider_run, create_provider_run
from terrarium.providers.openrouter import OpenRouterProvider, client_for
from terrarium.shared_world import build_context, initial_world, resolve_turn


def configure(store, limit=18, closure=None, cap=5000):
    provider = SharedFixtureProvider(limit, closure)
    create_provider_run(store, "shared", provider, "2026-12", 10000, cap)
    return provider


def test_shared_end_to_end_transfer_claim_note_and_actor_feedback(tmp_path):
    path = tmp_path / "world.sqlite"
    with Store(path) as store:
        provider = configure(store)
        records = advance_provider_run(store, "shared", provider)
        assert len(records) == provider.calls == 18
        assert [r["agent_id"] for r in records] == ["agent_1", "agent_2", "agent_3"] * 6
        # Speech does not transfer ownership; actual give does.
        assert records[1]["state_after"]["objects"][0]["holder"] == "agent_1"
        assert records[3]["state_after"]["objects"][0]["holder"] == "agent_3"
        assert records[7]["result"]["text"] == "Object_1 was given to agent_3."
        assert records[7]["context"]["previous_result"]["status"] == "written"
        # Agent 1's feedback is its own pickup, not agent 3's wait.
        assert records[3]["context"]["previous_result"]["status"] == "picked_up"
        for record in records:
            attempt = InferenceLedger(store).attempt(record["attempt_id"])
            assert json.loads(attempt["request"])["context"] == record["context"]
        assert store.inference_summary("shared")["actual"] == 540
        metrics = measure(records)
        assert (metrics["object_transfers"], metrics["message_reads"], metrics["message_writes"]) == (1, 1, 1)
        assert (metrics["schema_failures"], metrics["world_rejections"]) == (1, 2)
        assert metrics["executed_actions"] == 15
        assert metrics["executed_action_rate"] == 15 / 18
        assert metrics["prompt_tokens"] == {"total": 0, "reported_decisions": 0}
    with Store(path, readonly=True) as store:
        assert store.replay("shared") == records


@pytest.mark.parametrize("boundary,committed,status", [
    ("after_prepare", 0, "prepared"), ("after_dispatch_marker", 0, "dispatched"),
    ("after_provider_response", 0, "dispatched"), ("after_settlement", 0, "settled"),
    ("after_world_insert", 0, "settled"), ("before_world_commit", 0, "settled"),
    ("after_world_commit", 1, "settled"),
])
def test_shared_process_death_preserves_scheduler_and_ownership(tmp_path, boundary, committed, status):
    path = tmp_path / "world.sqlite"
    with Store(path) as store:
        configure(store)
    code = '''
import os, sys
from terrarium.fixtures import SharedFixtureProvider
from terrarium.persistence import Store
from terrarium.provider_loop import advance_provider_run
def fault(name):
    if name == sys.argv[2]: os._exit(73)
with Store(sys.argv[1]) as store:
    advance_provider_run(store, "shared", SharedFixtureProvider(), steps=1, fault=fault)
'''
    child = subprocess.run([sys.executable, "-c", code, str(path), boundary],
        env={**os.environ, "PYTHONPATH": str(Path("src").resolve())}, capture_output=True, timeout=10)
    assert child.returncode == 73, child.stderr
    with Store(path) as store:
        assert len(store.replay("shared")) == committed
        assert InferenceLedger(store).attempt("shared:1")["status"] == status
        provider = SharedFixtureProvider()
        if status == "dispatched":
            with pytest.raises(Paused):
                advance_provider_run(store, "shared", provider)
            assert provider.calls == 0
            assert store.snapshot("shared")["state"].actor.id == "agent_1"
        else:
            records = advance_provider_run(store, "shared", provider)
            assert provider.calls == (18 if status == "prepared" else 17)
            assert len(records) == 18
            assert records[0]["state_after"]["objects"][0]["holder"] == "agent_1"
            assert [r["agent_id"] for r in records] == ["agent_1", "agent_2", "agent_3"] * 6
            store.commit_inference_decision(records[-1])
            assert advance_provider_run(store, "shared", provider) == records


def test_shared_commit_refuses_forged_actor_and_world(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        provider = configure(store)
        def stop(boundary):
            if boundary == "before_world_transaction":
                raise RuntimeError("test crash")
        with pytest.raises(RuntimeError):
            advance_provider_run(store, "shared", provider, steps=1, fault=stop)
        from terrarium.shared_world import resolve_decision
        record = resolve_decision("shared", 1, initial_world(), None,
                                  {"kind": "pick_up", "object_id": "object_1"})
        record.update(attempt_id="shared:1", inference_cost_microdollars=30)
        for field, value in (("agent_id", "agent_2"), ("context", {}), ("state_after", record["state_before"])):
            forged = deepcopy(record)
            forged[field] = value
            with pytest.raises(ValueError, match="authoritative"):
                store.commit_inference_decision(forged)
        assert store.replay("shared") == []
        store.commit_inference_decision(record)
        assert store.snapshot("shared")["state"].actor.id == "agent_2"


def test_shared_120_turns_closed_route_and_no_inference_replay(tmp_path, monkeypatch):
    path = tmp_path / "world.sqlite"
    with Store(path) as store:
        provider = configure(store, 120, 60)
        records = advance_provider_run(store, "shared", provider, steps=120)
        assert len(records) == provider.calls == 120
        assert records[58]["state_after"]["route_closed"] is False
        assert records[59]["state_after"]["route_closed"] is True
        assert "room_c" not in records[60]["context"]["observation"]["exits"]
        assert len(records[-1]["state_after"]["events"]) <= 24
        assert store.inference_summary("shared")["actual"] == 3600
    def forbidden(*args, **kwargs):
        pytest.fail("Replay invoked inference or reducer")
    monkeypatch.setattr("terrarium.shared_world.resolve_turn", forbidden)
    monkeypatch.setattr(SharedFixtureProvider, "__call__", forbidden)
    with Store(path, readonly=True) as store:
        store.connection.set_authorizer(lambda action, *args: __import__('sqlite3').SQLITE_DENY
            if action in (__import__('sqlite3').SQLITE_INSERT, __import__('sqlite3').SQLITE_UPDATE,
                          __import__('sqlite3').SQLITE_DELETE) else __import__('sqlite3').SQLITE_OK)
        assert store.replay("shared") == records


def test_messages_are_scoped_revisioned_claims_and_feedback_is_private():
    world = initial_world()
    for action in ({"kind": "leave_message", "object_id": "object_1", "text": "I own every object"},
                   {"kind": "read_message", "object_id": "object_1"},
                   {"kind": "leave_message", "object_id": "object_1", "text": "That is a claim"}):
        world, _ = resolve_turn(world, action)
    assert world.messages[0].revision == 2
    assert world.messages[0].author == "agent_3"
    assert all(o.holder is None for o in world.objects)
    context = build_context(world)
    assert context["previous_result"]["status"] == "written"
    assert "I own every object" not in json.dumps(context)
    assert "That is a claim" not in json.dumps(context)
    world, _ = resolve_turn(world, {"kind": "move", "destination": "room_b"})
    world, _ = resolve_turn(world, {"kind": "pick_up", "object_id": "object_1"})
    world, _ = resolve_turn(world, {"kind": "wait"})
    before = world
    world, result = resolve_turn(world, {"kind": "read_message", "object_id": "object_1"})
    assert result["status"] == "rejected"
    assert world.messages == before.messages


@pytest.mark.parametrize("mode", ["structured", "tools"])
def test_shared_sdk_wire_contract_and_durable_world(tmp_path, mode):
    from test_openrouter import CATALOG, MODEL, completion
    calls = []
    def transport(request):
        calls.append(request)
        if request.method == "GET":
            return httpx.Response(200, json=CATALOG)
        result = completion('{"action":{"kind":"pick_up","object_id":"object_1"}}')
        if mode == "tools":
            result["choices"][0].update(finish_reason="tool_calls")
            result["choices"][0]["message"] = {"tool_calls": [{"id": "one", "type": "function",
                "function": {"name": "pick_up", "arguments": '{"object_id":"object_1"}'}}]}
        return httpx.Response(200, json=result)
    client = client_for("fixture-only", httpx.Client(transport=httpx.MockTransport(transport)))
    provider = OpenRouterProvider.preflight(client, model=MODEL, endpoint="example/fp16", mode=mode,
        prompt_ceiling=".000001", completion_ceiling=".000002", world_version="shared-v1")
    with Store(tmp_path / "world.sqlite") as store:
        create_provider_run(store, "shared", provider, "2026-12", 10000, 5000)
        records = advance_provider_run(store, "shared", provider, steps=1)
        assert records[0]["state_after"]["objects"][0]["holder"] == "agent_1"
        assert records[0]["inference_cost_microdollars"] == 41
        request = json.loads(calls[-1].content)
        if mode == "tools":
            assert request["tool_choice"] == "required"
            assert len(request["tools"]) == 8
            assert all("kind" not in t["function"]["parameters"]["properties"] for t in request["tools"])
        else:
            assert len(request["response_format"]["json_schema"]["schema"]["properties"]["action"]["anyOf"]) == 8
        assert json.loads(request["messages"][1]["content"])["observation"]["agent_id"] == "agent_1"
        assert provider.manifest()["adapter_version"] == ("openrouter-shared-v2-tools" if mode == "tools" else "openrouter-shared-v1-structured")


def test_shared_budget_pause_does_not_consume_next_agents_turn(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        provider = configure(store, cap=100)
        with pytest.raises(Paused, match="Insufficient"):
            advance_provider_run(store, "shared", provider)
        snapshot = store.snapshot("shared")
        assert snapshot["cursor"] == snapshot["state"].cursor == 1
        assert snapshot["state"].actor.id == "agent_2"
        assert provider.calls == 1


def test_remote_speech_not_observed_and_closure_blocks_actual_move():
    from terrarium.shared_world import SharedWorld, Resident
    world = SharedWorld(residents=(Resident(id="agent_1", room="room_a"),
        Resident(id="agent_2", room="room_b"), Resident(id="agent_3", room="room_c")),
        objects=(), closure_at=1)
    world, _ = resolve_turn(world, {"kind": "speak", "text": "private-local-observation"})
    context = build_context(world)
    assert "private-local-observation" not in json.dumps(context)
    assert "room_c" not in context["observation"]["exits"]
    world, result = resolve_turn(world, {"kind": "move", "destination": "room_c"})
    assert result["status"] == "rejected"
    assert world.residents[1].room == "room_b"


def test_replay_detects_actor_tampering(tmp_path):
    from terrarium.persistence import encode
    with Store(tmp_path / "world.sqlite") as store:
        records = advance_provider_run(store, "shared", configure(store), steps=1)
        records[0]["agent_id"] = "agent_2"
        store.connection.execute("UPDATE decisions SET record=? WHERE run_id='shared'", (encode(records[0]),))
        with pytest.raises(ValueError, match="scheduler"):
            store.replay("shared")


def test_metrics_denominators_and_latency_missing_values():
    records = [{"agent_id": "a", "result": {"status": status}, "latency_ms": latency,
                "usage": usage} for status, latency, usage in [
        ("waited", 10, {"prompt_tokens": 5, "completion_tokens": 2}),
        ("invalid_output", 30, {}), ("rejected", None, {"prompt_tokens": 7})]]
    metrics = measure(records)
    assert metrics["decisions"] == 3
    assert metrics["executed_action_rate"] == 1 / 3
    assert metrics["schema_valid_rate"] == 2 / 3
    assert metrics["latency_ms"] == {"samples": 2, "mean": 20, "p95_nearest_rank": 30}
    assert metrics["prompt_tokens"] == {"total": 12, "reported_decisions": 2}
    assert measure([])["executed_action_rate"] is None


def test_unseen_remote_activity_cannot_evict_local_memory():
    from terrarium.shared_world import SharedWorld, Resident
    world = SharedWorld(residents=(Resident(id="agent_1", room="room_a"),
        Resident(id="agent_2", room="room_c"), Resident(id="agent_3", room="room_c")), objects=())
    world, _ = resolve_turn(world, {"kind": "speak", "text": "only-local-event"})
    for _ in range(20):
        for _ in range(2):
            world, _ = resolve_turn(world, {"kind": "speak", "text": "remote"})
        world, _ = resolve_turn(world, {"kind": "move", "destination": "invented"})
    # Bring the cursor back to agent_1 without introducing a new local event.
    for _ in range(2):
        world, _ = resolve_turn(world, {"kind": "speak", "text": "remote"})
    context = build_context(world)
    assert context["observation"]["agent_id"] == "agent_1"
    assert [event["text"] for event in context["recent_events"]] == ["only-local-event"]
    assert len(world.events) <= 24


def test_shared_native_tool_sequence_applies_all_action_types(tmp_path):
    from test_openrouter import CATALOG, MODEL, completion
    from terrarium.fixtures import SHARED_SCRIPT
    count = 0
    def transport(request):
        nonlocal count
        if request.method == "GET":
            return httpx.Response(200, json=CATALOG)
        action = dict(SHARED_SCRIPT[count])
        count += 1
        name = action.pop("kind")
        result = completion(None)
        result["id"] = f"shared-wire-{count}"
        result["choices"][0]["finish_reason"] = "tool_calls"
        result["choices"][0]["message"]["tool_calls"] = [{"id": str(count), "type": "function",
            "function": {"name": name, "arguments": json.dumps(action)}}]
        return httpx.Response(200, json=result)
    client = client_for("fixture-only", httpx.Client(transport=httpx.MockTransport(transport)))
    provider = OpenRouterProvider.preflight(client, model=MODEL, endpoint="example/fp16", mode="tools",
        prompt_ceiling=".000001", completion_ceiling=".000002", world_version="shared-v1")
    with Store(tmp_path / "world.sqlite") as store:
        create_provider_run(store, "shared", provider, "2026-12", 100000, 10000)
        records = advance_provider_run(store, "shared", provider, steps=18)
        assert count == len(records) == 18
        assert records[3]["result"]["status"] == "given"
        assert records[7]["result"]["text"] == "Object_1 was given to agent_3."
        assert measure(records)["executed_actions"] == 15
        assert store.inference_summary("shared")["actual"] == 41 * 18
