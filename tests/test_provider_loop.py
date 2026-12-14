import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from terrarium.fixtures import FakeProvider
from terrarium.inference import InferenceLedger, Paused
from terrarium.persistence import Store
from terrarium.fixtures import FixtureProvider, advance_fake_run, create_fake_run


def test_fake_loop_bills_rejections_and_preserves_context(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        create_fake_run(store, "demo", "2026-12")
        provider = FixtureProvider()
        records = advance_fake_run(store, "demo", provider=provider)
        assert len(records) == provider.calls == 18
        assert records[2]["result"]["status"] == "rejected"
        assert records[3]["result"]["status"] == "invalid_output"
        for index, record in enumerate(records):
            assert record["inference_cost_microdollars"] == 30
            attempt = InferenceLedger(store).attempt(record["attempt_id"])
            assert json.loads(attempt["request"])["context"] == record["context"]
            if index:
                assert record["context"]["previous_result"] == records[index - 1]["result"]
        assert InferenceLedger(store).budget_status("demo")["run_budget"]["actual"] == 540
        assert advance_fake_run(store, "demo", provider=provider) == records
        assert provider.calls == 18


@pytest.mark.parametrize("boundary,committed,status", [
    ("after_prepare", 0, "prepared"),
    ("after_dispatch_marker", 0, "dispatched"),
    ("after_provider_response", 0, "dispatched"),
    ("after_settlement", 0, "settled"),
    ("before_world_transaction", 0, "settled"),
    ("after_world_insert", 0, "settled"),
    ("before_world_commit", 0, "settled"),
    ("after_world_commit", 1, "settled"),
])
def test_process_crash_between_inference_and_world(tmp_path, boundary, committed, status):
    path = tmp_path / "world.sqlite"
    with Store(path) as store:
        create_fake_run(store, "demo", "2026-12")
    code = """
import os, sys
from terrarium.persistence import Store
from terrarium.fixtures import advance_fake_run
def crash(boundary):
    if boundary == sys.argv[2]:
        os._exit(73)
with Store(sys.argv[1]) as store:
    advance_fake_run(store, 'demo', steps=1, fault=crash)
"""
    process = subprocess.run([sys.executable, "-c", code, str(path), boundary],
        env={**os.environ, "PYTHONPATH": str(Path("src").resolve())},
        capture_output=True, text=True, timeout=10)
    assert process.returncode == 73, process.stderr
    with Store(path) as store:
        ledger = InferenceLedger(store)
        assert len(store.replay("demo")) == committed
        assert ledger.attempt("demo:1")["status"] == status
        provider = FixtureProvider()
        if status == "dispatched":
            with pytest.raises(Paused):
                advance_fake_run(store, "demo", provider=provider)
            assert provider.calls == 0
            assert store.replay("demo") == []
            assert ledger.budget_status("demo")["run_budget"]["reserved"] == 80
        else:
            # Finish decision 1 only, using its response when already settled.
            if not committed:
                advance_fake_run(store, "demo", steps=1, provider=provider)
            records = store.replay("demo")
            assert len(records) == 1
            assert provider.calls == (1 if status == "prepared" else 0)
            assert records[0]["state_after"] == {"location": "room_b"}
            assert ledger.budget_status("demo")["run_budget"]["actual"] == 30
            store.commit_inference_decision(records[0])
            assert store.replay("demo") == records


def test_budget_pause_happens_before_provider_and_world_effect(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        create_fake_run(store, "demo", "2026-12", run_cap=100)
        provider = FixtureProvider()
        with pytest.raises(Paused, match="Insufficient"):
            advance_fake_run(store, "demo", provider=provider)
        assert provider.calls == 1
        assert len(store.replay("demo")) == 1


def test_timeout_does_not_advance_world(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        create_fake_run(store, "demo", "2026-12")
        provider = FakeProvider(timeout=True)
        with pytest.raises(TimeoutError):
            advance_fake_run(store, "demo", provider=provider)
        assert store.replay("demo") == []
        with pytest.raises(Paused):
            advance_fake_run(store, "demo", provider=provider)
        assert provider.calls == 1


@pytest.mark.parametrize("field,value", [
    ("state_after", {"location": "room_c"}),
    ("result", {"status": "waited", "reason": None}),
    ("context", {"instructions": "fabricated"}),
])
def test_authoritative_commit_rejects_inconsistent_caller_effect(tmp_path, field, value):
    from copy import deepcopy
    with Store(tmp_path / "world.sqlite") as store:
        create_fake_run(store, "demo", "2026-12")
        def stop(boundary):
            if boundary == "before_world_transaction":
                raise RuntimeError("test pause")
        with pytest.raises(RuntimeError):
            advance_fake_run(store, "demo", steps=1, fault=stop)
        from terrarium.decisions import resolve_decision
        from terrarium.world import WorldState
        record = resolve_decision("demo", 1, WorldState(), None, {"kind": "move", "destination": "room_b"})
        record.update(attempt_id="demo:1", inference_cost_microdollars=30)
        corrupt = deepcopy(record)
        corrupt[field] = value
        with pytest.raises(ValueError, match="authoritative"):
            store.commit_inference_decision(corrupt)
        assert store.replay("demo") == []
        store.commit_inference_decision(record)
        store.commit_inference_decision(record)
        assert len(store.replay("demo")) == 1


def test_shared_loop_performs_full_history_verification_only_at_boundaries(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        create_fake_run(store, "demo", "2026-12")
        original = store.replay
        traversals = []
        def counted(run_id):
            records = original(run_id)
            traversals.append(len(records))
            return records
        store.replay = counted
        records = advance_fake_run(store, "demo")
        assert len(records) == 18
        assert traversals == [0, 18]
