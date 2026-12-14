import os
import subprocess
import sys
from pathlib import Path

import pytest

from terrarium.fixtures import FakeProvider
from terrarium.inference import InferenceLedger, Paused
from terrarium.providers.base import ProviderResult
from terrarium.persistence import Store


def setup_ledger(path, run_cap=100, monthly_cap=150):
    store = Store(path)
    store.create_run("a")
    ledger = InferenceLedger(store)
    ledger.configure("a", "2026-12", monthly_cap, run_cap)
    return store, ledger


def test_settlement_releases_unused_reserve_and_caches_response(tmp_path):
    store, ledger = setup_ledger(tmp_path / "test.sqlite")
    with store:
        ledger.prepare("one", "a", 1, {"model": "fake", "max_tokens": 20}, 80)
        provider = FakeProvider()
        response = ledger.execute("one", provider)
        assert ledger.execute("one", provider) == response
        assert provider.calls == 1
        assert ledger.attempt("one")["actual"] == 30
        assert ledger.attempt("one")["latency_ms"] >= 0
        ledger.prepare("two", "a", 2, {}, 70)
        assert ledger.budget_status("a")["run_budget"] == {
            "cap": 100, "actual": 30, "reserved": 70, "available": 0, "paused": False,
        }
        with pytest.raises(Paused, match="Insufficient"):
            ledger.prepare("three", "a", 3, {}, 1)


def test_monthly_limit_is_shared_across_runs(tmp_path):
    store, ledger = setup_ledger(tmp_path / "test.sqlite", monthly_cap=100)
    with store:
        store.create_run("b")
        ledger.configure("b", "2026-12", 100, 100)
        ledger.prepare("one", "a", 1, {}, 70)
        with pytest.raises(Paused):
            ledger.prepare("two", "b", 1, {}, 40)
        assert store.connection.execute("SELECT COUNT(*) FROM inference_attempts").fetchone()[0] == 1


def test_timeout_retains_reservation_and_blocks_new_requests(tmp_path):
    path = tmp_path / "test.sqlite"
    store, ledger = setup_ledger(path)
    with store:
        ledger.prepare("one", "a", 1, {}, 80)
        provider = FakeProvider(timeout=True)
        with pytest.raises(TimeoutError):
            ledger.execute("one", provider)
        assert ledger.attempt("one")["reserve"] == 80
        assert ledger.budget_status("a")["run_budget"]["paused"] is True
        events = [row[0] for row in store.connection.execute("SELECT event FROM inference_audit ORDER BY id")]
        assert events == ["reserved", "dispatch_marked", "dispatch_failed"]
    with Store(path) as reopened:
        ledger = InferenceLedger(reopened)
        with pytest.raises(Paused):
            ledger.execute("one", provider)
        with pytest.raises(Paused):
            ledger.prepare("two", "a", 2, {}, 1)
        assert provider.calls == 1
        # Explicit reconciliation with a provider receipt, not an assumed refund.
        ledger.settle("one", ProviderResult({}, 25, {}, "receipt-1"), evidence="fixture receipt")
        ledger.prepare("two", "a", 2, {}, 75)


def test_overrun_records_actual_cost_and_pauses_budget(tmp_path):
    store, ledger = setup_ledger(tmp_path / "test.sqlite")
    with store:
        ledger.prepare("one", "a", 1, {}, 20)
        with pytest.raises(Paused, match="exceeded"):
            ledger.execute("one", FakeProvider(cost=120))
        assert ledger.attempt("one")["actual"] == 120
        with pytest.raises(Paused):
            ledger.prepare("two", "a", 2, {}, 0)


def test_attempt_identity_and_money_validation(tmp_path):
    store, ledger = setup_ledger(tmp_path / "test.sqlite")
    with store:
        ledger.prepare("one", "a", 1, {}, 20)
        ledger.prepare("one", "a", 1, {}, 20)
        with pytest.raises(ValueError, match="different"):
            ledger.prepare("one", "a", 1, {"different": True}, 20)
        for invalid in (-1, 0.5, True):
            with pytest.raises(ValueError):
                ledger.prepare("two", "a", 2, {}, invalid)


def test_billed_malformed_action_still_settles(tmp_path):
    store, ledger = setup_ledger(tmp_path / "test.sqlite")
    with store:
        ledger.prepare("one", "a", 1, {}, 80)
        response = ledger.execute("one", lambda request: ProviderResult(
            {"kind": "move"}, 25, {"output_tokens": 4}, "fake-invalid-action"))
        assert response["proposal"] == {"kind": "move"}
        assert ledger.attempt("one")["status"] == "settled"
        assert ledger.budget_status("a")["run_budget"]["actual"] == 25
        assert store.replay("a") == []


def test_second_connection_sees_existing_reservations(tmp_path):
    path = tmp_path / "test.sqlite"
    store, ledger = setup_ledger(path)
    with store, Store(path) as other_store:
        other = InferenceLedger(other_store)
        ledger.prepare("one", "a", 1, {}, 80)
        with pytest.raises(Paused, match="Insufficient"):
            other.prepare("two", "a", 2, {}, 30)


@pytest.mark.parametrize("boundary,status,calls", [
    ("prepared", "prepared", 1),
    ("after_dispatch_marker", "dispatched", 0),
    ("after_provider_response", "dispatched", 0),
    ("after_settlement", "settled", 0),
])
def test_process_death_never_redispatches_uncertain_attempt(tmp_path, boundary, status, calls):
    path = tmp_path / "test.sqlite"
    store, ledger = setup_ledger(path)
    with store:
        pass
    code = """
import os, sys
from terrarium.persistence import Store
from terrarium.inference import InferenceLedger
from terrarium.fixtures import FakeProvider
def crash(boundary):
    if boundary == sys.argv[2]:
        os._exit(72)
with Store(sys.argv[1]) as store:
    ledger = InferenceLedger(store)
    ledger.prepare('one', 'a', 1, {}, 80)
    crash('prepared')
    ledger.execute('one', FakeProvider(), fault=crash)
"""
    process = subprocess.run([sys.executable, "-c", code, str(path), boundary],
        env={**os.environ, "PYTHONPATH": str(Path("src").resolve())},
        capture_output=True, text=True, timeout=10)
    assert process.returncode == 72, process.stderr
    with Store(path) as reopened:
        ledger = InferenceLedger(reopened)
        assert ledger.attempt("one")["status"] == status
        provider = FakeProvider()
        if status == "dispatched":
            with pytest.raises(Paused):
                ledger.execute("one", provider)
        else:
            ledger.execute("one", provider)
        assert provider.calls == calls
        assert reopened.replay("a") == []  # Inference is not a world effect.
