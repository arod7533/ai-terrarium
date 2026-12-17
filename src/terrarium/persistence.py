"""Single-writer SQLite ledger. No external calls may run inside these transactions."""

import hashlib
import json
import sqlite3
from pathlib import Path

from terrarium.decisions import CONTEXT_VERSION, resolve_decision
from terrarium.world import WorldState
from terrarium.domain import runtime


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def state_hash(state):
    return hashlib.sha256(encode(state).encode()).hexdigest()


def manifest():
    from terrarium.fixtures import SCRIPT
    return {"rules_version": "rooms-v1", "context_version": CONTEXT_VERSION,
            "provider": "scripted", "script": SCRIPT,
            "initial_state": WorldState().model_dump()}


class Store:
    def __init__(self, path, readonly=False):
        self.readonly = readonly
        self.connection = sqlite3.connect(
            Path(path).resolve().as_uri() + "?mode=ro" if readonly else path,
            uri=readonly, isolation_level=None,
        )
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys=ON")
        version = self.connection.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1) or (readonly and version != 1):
            self.connection.close()
            raise ValueError("Unsupported ledger schema")
        if not readonly:
            self.connection.execute("PRAGMA journal_mode=WAL")
            self.connection.execute("PRAGMA synchronous=FULL")
            self.connection.executescript("""
                BEGIN IMMEDIATE;
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    manifest TEXT NOT NULL,
                    state TEXT NOT NULL,
                    cursor INTEGER NOT NULL CHECK(cursor >= 0)
                );
                CREATE TABLE IF NOT EXISTS decisions (
                    run_id TEXT NOT NULL REFERENCES runs(run_id),
                    decision_id INTEGER NOT NULL CHECK(decision_id > 0),
                    record TEXT NOT NULL,
                    state_hash TEXT NOT NULL,
                    PRIMARY KEY(run_id, decision_id)
                );
                PRAGMA user_version=1;
                COMMIT;
            """)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.connection.close()

    def create_run(self, run_id):
        self.connection.execute(
            "INSERT INTO runs VALUES (?, ?, ?, 0)",
            (run_id, encode(manifest()), encode(WorldState().model_dump())),
        )

    def _run(self, run_id):
        row = self.connection.execute("SELECT * FROM runs WHERE run_id=?", (run_id,)).fetchone()
        if row is None:
            raise ValueError(f"Unknown run: {run_id}")
        return row

    def _previous(self, run):
        if run["cursor"] == 0:
            return None
        row = self.connection.execute("SELECT record FROM decisions WHERE run_id=? AND decision_id=?",
                                      (run["run_id"], run["cursor"])).fetchone()
        if row is None:
            raise ValueError("Missing decision at committed cursor")
        record = json.loads(row[0])
        if record["state_after"] != json.loads(run["state"]):
            raise ValueError("Last decision differs from current state")
        return record["result"]

    def snapshot(self, run_id):
        """Read scheduling state and last feedback in one consistent read transaction."""
        self.connection.execute("BEGIN")
        try:
            run = self._run(run_id)
            return {"manifest": json.loads(run["manifest"]), "cursor": run["cursor"],
                    "state": runtime(json.loads(run["manifest"]))[0].model_validate_json(run["state"]),
                    "previous": self._previous(run)}
        finally:
            self.connection.rollback()

    def commit_inference_decision(self, record, fault=lambda boundary: None):
        """Atomically apply a settled response once, without external I/O."""
        self.connection.execute("BEGIN IMMEDIATE")
        try:
            run = self._run(record["run_id"])
            existing = self.connection.execute(
                "SELECT record FROM decisions WHERE run_id=? AND decision_id=?",
                (record["run_id"], record["decision_id"]),
            ).fetchone()
            if existing:
                if json.loads(existing["record"]) != record:
                    raise ValueError("Committed decision differs")
                self.connection.rollback()
                return
            attempt = self.connection.execute(
                "SELECT * FROM inference_attempts WHERE attempt_id=?", (record["attempt_id"],)
            ).fetchone()
            if (attempt is None or attempt["status"] != "settled"
                    or attempt["run_id"] != record["run_id"]
                    or attempt["decision_id"] != record["decision_id"]
                    or json.loads(attempt["response"]).get("metadata", {}).get("pause_reason")
                    or json.loads(attempt["response"])["proposal"] != record["proposal"]
                    or attempt["actual"] != record["inference_cost_microdollars"]):
                raise ValueError("World decision requires matching settled inference")
            if (run["cursor"] + 1 != record["decision_id"]
                    or json.loads(run["state"]) != record["state_before"]):
                raise ValueError("World state changed before decision commit")
            state_type, rules = runtime(json.loads(run["manifest"]))
            expected = rules.resolve_decision(record["run_id"], record["decision_id"],
                                        state_type.model_validate_json(run["state"]),
                                        self._previous(run), record["proposal"])
            if any(record[key] != expected[key] for key in ("agent_id", "state_after", "result", "context")):
                raise ValueError("World effect or context differs from authoritative rules")
            self.connection.execute("INSERT INTO decisions VALUES (?,?,?,?)", (
                record["run_id"], record["decision_id"], encode(record), state_hash(record["state_after"])))
            fault("after_world_insert")
            self.connection.execute("UPDATE runs SET state=?,cursor=? WHERE run_id=?", (
                encode(record["state_after"]), record["decision_id"], record["run_id"]))
            fault("before_world_commit")
            self.connection.commit()
        except BaseException:
            self.connection.rollback()
            raise
        fault("after_world_commit")

    def inference_summary(self, run_id):
        """Read attempt accounting without initializing writable ledger tables."""
        self.connection.execute("BEGIN")
        try:
            if not self.connection.execute("SELECT 1 FROM sqlite_master WHERE name='inference_attempts'").fetchone():
                return None
            if not self.connection.execute("SELECT 1 FROM inference_runs WHERE run_id=?", (run_id,)).fetchone():
                return None
            columns = {row[1] for row in self.connection.execute("PRAGMA table_info(inference_attempts)")}
            pause = "pause_reason IS NOT NULL" if "pause_reason" in columns else "json_extract(response,'$.metadata.pause_reason') IS NOT NULL"
            row = self.connection.execute(f"""SELECT COUNT(*) attempts,
                COALESCE(SUM(status!='prepared'),0) dispatched_attempts,
                COALESCE(SUM(actual),0) actual,
                COALESCE(SUM(CASE WHEN status IN ('prepared','dispatched') THEN reserve ELSE 0 END),0) reserved,
                COALESCE(SUM(status='dispatched'),0) unresolved_attempts,
                COALESCE(MAX(status IN ('dispatched','overrun') OR {pause}),0) paused
                FROM inference_attempts WHERE run_id=?""", (run_id,)).fetchone()
            return {**dict(row), "paused": bool(row["paused"])}
        finally:
            self.connection.rollback()

    def advance(self, run_id, steps=18, fault=lambda boundary: None):
        """Commit up to steps NEW decisions; fault is a test-only crash hook."""
        from terrarium.fixtures import SCRIPT
        if steps < 0:
            raise ValueError("steps must be nonnegative")
        self.replay(run_id)  # Verify committed history before continuing.
        if json.loads(self._run(run_id)["manifest"]) != manifest():
            raise ValueError("Run configuration differs from current runtime; refusing resume")
        for _ in range(steps):
            self.connection.execute("BEGIN IMMEDIATE")
            try:
                run = self._run(run_id)
                cursor = run["cursor"]
                if cursor == len(SCRIPT):
                    self.connection.rollback()
                    break
                previous = self.connection.execute(
                    "SELECT record FROM decisions WHERE run_id=? AND decision_id=?",
                    (run_id, cursor),
                ).fetchone()
                record = resolve_decision(
                    run_id, cursor + 1, WorldState.model_validate_json(run["state"]),
                    json.loads(previous["record"])["result"] if previous else None,
                    SCRIPT[cursor],
                )
                record["provider"] = "scripted"
                self.connection.execute("INSERT INTO decisions VALUES (?, ?, ?, ?)",
                    (run_id, cursor + 1, encode(record), state_hash(record["state_after"])))
                fault("after_insert")
                self.connection.execute("UPDATE runs SET state=?, cursor=? WHERE run_id=?",
                    (encode(record["state_after"]), cursor + 1, run_id))
                fault("before_commit")
                self.connection.commit()
            except BaseException:
                self.connection.rollback()
                raise
            fault("after_commit")

    def replay(self, run_id):
        """Read recorded state transitions only: no resolver or provider invocation."""
        self.connection.execute("BEGIN")
        try:
            run = self._run(run_id)
            config = json.loads(run["manifest"])
            state = config["initial_state"]
            records = []
            rows = self.connection.execute(
                "SELECT * FROM decisions WHERE run_id=? ORDER BY decision_id", (run_id,))
            for expected, row in enumerate(rows, start=1):
                record = json.loads(row["record"])
                if (row["decision_id"] != expected or record["decision_id"] != expected
                        or record["run_id"] != run_id or record["state_before"] != state
                        or state_hash(record["state_after"]) != row["state_hash"]):
                    raise ValueError("Decision ledger integrity check failed")
                if config["rules_version"] == "shared-v1":
                    actors = state["residents"]
                    if (state["cursor"] != expected - 1 or record["state_after"]["cursor"] != expected
                            or record["agent_id"] != actors[(expected - 1) % len(actors)]["id"]
                            or record["schema_version"] != 2):
                        raise ValueError("Shared scheduler identity differs from ledger")
                state = record["state_after"]
                # Earlier scripted records used a zero-valued display currency field.
                if ("inference_cost_microdollars" not in record
                        and record.get("provider") == "scripted"
                        and record.get("inference_cost_usd") == 0):
                    record["inference_cost_microdollars"] = 0
                records.append(record)
            if len(records) != run["cursor"] or state != json.loads(run["state"]):
                raise ValueError("Materialized state/cursor differs from ledger")
            return records
        finally:
            self.connection.rollback()
