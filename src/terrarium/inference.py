"""Inference admission and recovery. Money is integer microdollars (USD / 1e6)."""

import json
from contextlib import contextmanager
from time import monotonic
from typing import Callable

from terrarium.persistence import encode
from terrarium.providers.base import ProviderResult


class Paused(RuntimeError):
    """Operator reconciliation or additional budget is required."""


def money(value):
    if type(value) is not int or value < 0:
        raise ValueError("Money must be a nonnegative integer number of microdollars")
    return value


class InferenceLedger:
    def __init__(self, store):
        self.db = store.connection
        self.db.executescript("""
            BEGIN IMMEDIATE;
            CREATE TABLE IF NOT EXISTS inference_budgets (
                budget_id TEXT PRIMARY KEY, cap INTEGER NOT NULL CHECK(cap>=0)
            );
            CREATE TABLE IF NOT EXISTS inference_runs (
                run_id TEXT PRIMARY KEY REFERENCES runs(run_id),
                month_budget TEXT NOT NULL REFERENCES inference_budgets(budget_id),
                run_budget TEXT NOT NULL UNIQUE REFERENCES inference_budgets(budget_id)
            );
            CREATE TABLE IF NOT EXISTS inference_attempts (
                attempt_id TEXT PRIMARY KEY,
                run_id TEXT NOT NULL REFERENCES inference_runs(run_id),
                decision_id INTEGER NOT NULL CHECK(decision_id>0),
                request TEXT NOT NULL, reserve INTEGER NOT NULL CHECK(reserve>=0),
                status TEXT NOT NULL CHECK(status IN ('prepared','dispatched','settled','overrun')),
                response TEXT, actual INTEGER CHECK(actual>=0), latency_ms REAL,
                UNIQUE(run_id, decision_id)
            );
            CREATE TABLE IF NOT EXISTS inference_audit (
                id INTEGER PRIMARY KEY, attempt_id TEXT NOT NULL REFERENCES inference_attempts(attempt_id),
                event TEXT NOT NULL, detail TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            COMMIT;
        """)

    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def configure(self, run_id, month, monthly_cap, run_cap, run_manifest=None):
        """Create immutable limits; month is an explicitly selected accounting period."""
        money(monthly_cap)
        money(run_cap)
        monthly_id, run_budget = f"month:{month}", f"run:{run_id}"
        with self.transaction():
            if run_manifest is not None:
                self.db.execute("INSERT INTO runs VALUES (?,?,?,0)",
                                (run_id, encode(run_manifest), encode(run_manifest["initial_state"])))
            for key, cap in ((monthly_id, monthly_cap), (run_budget, run_cap)):
                self.db.execute("INSERT OR IGNORE INTO inference_budgets VALUES (?,?)", (key, cap))
                if self.db.execute("SELECT cap FROM inference_budgets WHERE budget_id=?", (key,)).fetchone()[0] != cap:
                    raise ValueError("Existing budget cap differs")
            self.db.execute("INSERT INTO inference_runs VALUES (?,?,?)", (run_id, monthly_id, run_budget))

    def _event(self, attempt_id, event, detail):
        self.db.execute("INSERT INTO inference_audit(attempt_id,event,detail) VALUES (?,?,?)",
                        (attempt_id, event, encode(detail)))

    def attempt(self, attempt_id):
        row = self.db.execute("SELECT * FROM inference_attempts WHERE attempt_id=?", (attempt_id,)).fetchone()
        if row is None:
            raise ValueError("Unknown inference attempt")
        return dict(row)

    def _admit(self, run_id, reserve, exclude=None):
        config = self.db.execute("SELECT * FROM inference_runs WHERE run_id=?", (run_id,)).fetchone()
        if config is None:
            raise ValueError("Inference budgets not configured")
        for field in ("month_budget", "run_budget"):
            budget_id = config[field]
            rows = self.db.execute(f"""
                SELECT a.* FROM inference_attempts a JOIN inference_runs r USING(run_id)
                WHERE r.{field}=? AND (? IS NULL OR a.attempt_id!=?)
            """, (budget_id, exclude, exclude)).fetchall()
            if any(row["status"] in ("dispatched", "overrun") or
                   (row["response"] and json.loads(row["response"]).get("metadata", {}).get("pause_reason"))
                   for row in rows):
                raise Paused("Unresolved dispatch or billing overrun blocks this budget")
            held = sum(row["actual"] if row["status"] == "settled" else row["reserve"] for row in rows)
            cap = self.db.execute("SELECT cap FROM inference_budgets WHERE budget_id=?", (budget_id,)).fetchone()[0]
            if held + reserve > cap:
                raise Paused("Insufficient budget")

    def prepare(self, attempt_id, run_id, decision_id, request, reserve):
        money(reserve)
        if type(decision_id) is not int or decision_id < 1:
            raise ValueError("decision_id must be positive")
        # Serialize before reserving; the exact request is retained for recovery.
        payload = encode(request)
        with self.transaction():
            existing = self.db.execute("SELECT * FROM inference_attempts WHERE attempt_id=?", (attempt_id,)).fetchone()
            if existing:
                if (existing["run_id"], existing["decision_id"], existing["request"], existing["reserve"]) != (run_id, decision_id, payload, reserve):
                    raise ValueError("Attempt identity reused with different inputs")
                return dict(existing)
            self._admit(run_id, reserve)
            self.db.execute("INSERT INTO inference_attempts(attempt_id,run_id,decision_id,request,reserve,status) VALUES (?,?,?,?,?,'prepared')",
                            (attempt_id, run_id, decision_id, payload, reserve))
            self._event(attempt_id, "reserved", {"microdollars": reserve})
        return self.attempt(attempt_id)

    def settle(self, attempt_id, result, latency_ms=None, evidence=None):
        """Persist billed results even when the proposed world action is invalid."""
        money(result.cost_microdollars)
        if not result.provider_request_id or not isinstance(result.usage, dict):
            raise ValueError("Provider receipt and usage required")
        response = encode({"proposal": result.proposal, "usage": result.usage,
                           "provider_request_id": result.provider_request_id, "metadata": result.metadata})
        with self.transaction():
            row = self.attempt(attempt_id)
            if row["status"] != "dispatched":
                raise ValueError("Only dispatched attempts can be settled")
            status = "overrun" if result.cost_microdollars > row["reserve"] else "settled"
            self.db.execute("UPDATE inference_attempts SET status=?,response=?,actual=?,latency_ms=? WHERE attempt_id=?",
                            (status, response, result.cost_microdollars, latency_ms, attempt_id))
            self._event(attempt_id, status, {"actual_microdollars": result.cost_microdollars, "evidence": evidence})

    def execute(self, attempt_id, provider: Callable[[dict], ProviderResult], fault=lambda boundary: None):
        with self.transaction():
            row = self.attempt(attempt_id)
            if row["status"] == "settled":
                response = json.loads(row["response"])
                if response.get("metadata", {}).get("pause_reason"):
                    raise Paused(response["metadata"]["pause_reason"])
                return response
            if row["status"] != "prepared":
                raise Paused("Potentially billed request cannot be automatically resent")
            self._admit(row["run_id"], row["reserve"], exclude=attempt_id)
            self.db.execute("UPDATE inference_attempts SET status='dispatched' WHERE attempt_id=?", (attempt_id,))
            self._event(attempt_id, "dispatch_marked", {})
        # No transaction spans the external call. Any failure retains the reservation.
        fault("after_dispatch_marker")
        start = monotonic()
        try:
            result = provider(json.loads(row["request"]))
        except Exception as error:
            with self.transaction():
                # Error messages may contain secrets or raw transport payloads.
                self._event(attempt_id, "dispatch_failed", {"error_type": type(error).__name__})
            raise
        fault("after_provider_response")
        self.settle(attempt_id, result, (monotonic() - start) * 1000)
        fault("after_settlement")
        if self.attempt(attempt_id)["status"] == "overrun":
            raise Paused("Actual billing exceeded reservation; recorded and paused")
        response = json.loads(self.attempt(attempt_id)["response"])
        if response.get("metadata", {}).get("pause_reason"):
            raise Paused(response["metadata"]["pause_reason"])
        return response

    def budget_status(self, run_id):
        """Inspect confirmed charges and outstanding holds, without releasing them."""
        config = self.db.execute("SELECT * FROM inference_runs WHERE run_id=?", (run_id,)).fetchone()
        if config is None:
            raise ValueError("Inference budgets not configured")
        result = {}
        for field in ("month_budget", "run_budget"):
            rows = self.db.execute(f"""SELECT a.* FROM inference_attempts a
                JOIN inference_runs r USING(run_id) WHERE r.{field}=?""", (config[field],)).fetchall()
            actual = sum(row["actual"] or 0 for row in rows)
            reserved = sum(row["reserve"] for row in rows if row["status"] in ("prepared", "dispatched"))
            cap = self.db.execute("SELECT cap FROM inference_budgets WHERE budget_id=?", (config[field],)).fetchone()[0]
            result[field] = {"cap": cap, "actual": actual, "reserved": reserved,
                             "available": cap - actual - reserved,
                             "paused": any(row["status"] in ("dispatched", "overrun") or
                                 (row["response"] and json.loads(row["response"]).get("metadata", {}).get("pause_reason"))
                                 for row in rows)}
        return result
