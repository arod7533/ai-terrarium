import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from terrarium.persistence import Store, state_hash
from terrarium.runner import scripted_run


@pytest.mark.parametrize("boundary,committed", [
    ("after_insert", 0), ("before_commit", 0), ("after_commit", 1),
])
def test_process_death_and_resume(tmp_path, boundary, committed):
    path = tmp_path / "world.sqlite"
    with Store(path) as store:
        store.create_run("test")
    code = """
import os, sys
from terrarium.persistence import Store
def crash(boundary):
    if boundary == sys.argv[2]:
        os._exit(71)
with Store(sys.argv[1]) as store:
    store.advance('test', fault=crash)
"""
    process = subprocess.run(
        [sys.executable, "-c", code, str(path), boundary],
        env={**os.environ, "PYTHONPATH": str(Path("src").resolve())},
        capture_output=True, text=True, timeout=10,
    )
    assert process.returncode == 71, process.stderr
    with Store(path) as store:
        assert len(store.replay("test")) == committed
        store.advance("test")
        records = store.replay("test")
        assert len(records) == 18
        store.advance("test")
        assert store.replay("test") == records
    baseline = scripted_run()
    for actual, expected in zip(records, baseline, strict=True):
        assert {k: v for k, v in actual.items() if k != "run_id"} == {
            k: v for k, v in expected.items() if k != "run_id"}
    assert state_hash(records[-1]["state_after"]) == state_hash(baseline[-1]["state_after"])


def test_replay_is_readonly_and_never_resolves(tmp_path, monkeypatch):
    path = tmp_path / "world.sqlite"
    with Store(path) as store:
        store.create_run("test")
        store.advance("test", 3)
        expected = store.replay("test")
    def forbidden(*args, **kwargs):
        pytest.fail("Replay invoked decision logic")
    monkeypatch.setattr("terrarium.persistence.resolve_decision", forbidden)
    with Store(path, readonly=True) as store:
        assert store.replay("test") == expected
        with pytest.raises(sqlite3.OperationalError):
            store.create_run("another")


def test_duplicate_run_and_changed_configuration_are_rejected(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        store.create_run("test")
        with pytest.raises(sqlite3.IntegrityError):
            store.create_run("test")
        config = json.loads(store._run("test")["manifest"])
        config["rules_version"] = "different"
        store.connection.execute("UPDATE runs SET manifest=? WHERE run_id='test'", (json.dumps(config),))
        with pytest.raises(ValueError, match="configuration"):
            store.advance("test")


def test_replay_detects_materialized_state_drift(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        store.create_run("test")
        store.advance("test", 1)
        store.connection.execute("UPDATE runs SET cursor=0 WHERE run_id='test'")
        with pytest.raises(ValueError, match="differs"):
            store.replay("test")
