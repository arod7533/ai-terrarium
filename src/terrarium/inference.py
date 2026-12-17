"""Inference admission and recovery. Money is integer microdollars (USD / 1e6)."""

import json
from contextlib import contextmanager
from time import monotonic
from typing import Callable

from terrarium.persistence import encode
from terrarium.providers.base import ProviderResult, ReceivedResponse


class Paused(RuntimeError):
    """Operator reconciliation or additional budget is required."""


def money(value):
    if type(value) is not int or value < 0:
        raise ValueError("Money must be a nonnegative integer number of microdollars")
    return value


def accounting_mode(config):
    synthetic = config.get("synthetic")
    if synthetic is None and config.get("provider") == "scripted":
        synthetic = True  # Original scripted manifests predate this field.
    if type(synthetic) is not bool:
        raise ValueError("Run must explicitly identify synthetic or hosted accounting")
    return "synthetic" if synthetic else "hosted"


class InferenceLedger:
    def __init__(self, store):
        self.db = store.connection
        exists = self.db.execute("SELECT 1 FROM sqlite_master WHERE name='inference_schema'").fetchone()
        if exists:
            if self.db.execute("SELECT version FROM inference_schema").fetchone()[0] != 2:
                raise ValueError("Unsupported inference ledger schema")
            return
        self._migrate()

    @contextmanager
    def transaction(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def _migrate(self):
        """Atomically upgrade the original unversioned ledger; world schema is separate."""
        with self.transaction():
            # Another connection may have completed initialization while we waited.
            if self.db.execute("SELECT 1 FROM sqlite_master WHERE name='inference_schema'").fetchone():
                return
            statements = [
                "CREATE TABLE IF NOT EXISTS inference_budgets (budget_id TEXT PRIMARY KEY, cap INTEGER NOT NULL CHECK(cap>=0))",
                """CREATE TABLE IF NOT EXISTS inference_runs (
                    run_id TEXT PRIMARY KEY REFERENCES runs(run_id),
                    month_budget TEXT NOT NULL REFERENCES inference_budgets(budget_id),
                    run_budget TEXT NOT NULL UNIQUE REFERENCES inference_budgets(budget_id))""",
                """CREATE TABLE IF NOT EXISTS inference_attempts (
                    attempt_id TEXT PRIMARY KEY, run_id TEXT NOT NULL REFERENCES inference_runs(run_id),
                    decision_id INTEGER NOT NULL CHECK(decision_id>0), request TEXT NOT NULL,
                    reserve INTEGER NOT NULL CHECK(reserve>=0),
                    status TEXT NOT NULL CHECK(status IN ('prepared','dispatched','settled','overrun')),
                    response TEXT, actual INTEGER CHECK(actual>=0), latency_ms REAL,
                    UNIQUE(run_id, decision_id))""",
                """CREATE TABLE IF NOT EXISTS inference_audit (
                    id INTEGER PRIMARY KEY, attempt_id TEXT NOT NULL REFERENCES inference_attempts(attempt_id),
                    event TEXT NOT NULL, detail TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""",
            ]
            for statement in statements:
                self.db.execute(statement)
            columns = {row[1] for row in self.db.execute("PRAGMA table_info(inference_attempts)")}
            for column in ("pause_reason", "received_evidence"):
                if column not in columns:
                    self.db.execute(f"ALTER TABLE inference_attempts ADD COLUMN {column} TEXT")
            # Decode historical JSON once during migration, never in admission queries.
            for row in self.db.execute("SELECT attempt_id,response FROM inference_attempts WHERE response IS NOT NULL").fetchall():
                reason = json.loads(row["response"]).get("metadata", {}).get("pause_reason")
                self.db.execute("UPDATE inference_attempts SET pause_reason=? WHERE attempt_id=?", (reason, row["attempt_id"]))
            configs = self.db.execute("SELECT i.*,r.manifest FROM inference_runs i JOIN runs r USING(run_id)").fetchall()
            for row in configs:
                mode = accounting_mode(json.loads(row["manifest"]))
                month = row["month_budget"].removeprefix("month:")
                month_id, run_id = f"month:{mode}:{month}", f"run:{mode}:{row['run_id']}"
                for old, new in ((row["month_budget"], month_id), (row["run_budget"], run_id)):
                    cap = self.db.execute("SELECT cap FROM inference_budgets WHERE budget_id=?", (old,)).fetchone()[0]
                    self.db.execute("INSERT OR IGNORE INTO inference_budgets VALUES (?,?)", (new, cap))
                self.db.execute("UPDATE inference_runs SET month_budget=?,run_budget=? WHERE run_id=?",
                                (month_id, run_id, row["run_id"]))
            self.db.execute("DELETE FROM inference_budgets WHERE budget_id NOT IN (SELECT month_budget FROM inference_runs UNION SELECT run_budget FROM inference_runs)")
            self.db.execute("CREATE INDEX IF NOT EXISTS inference_month_runs ON inference_runs(month_budget,run_id)")
            self.db.execute("CREATE INDEX IF NOT EXISTS inference_balances ON inference_attempts(run_id,status,pause_reason,actual,reserve)")
            self.db.execute("CREATE TABLE inference_schema(version INTEGER NOT NULL)")
            self.db.execute("INSERT INTO inference_schema VALUES (2)")

    def configure(self, run_id, month, monthly_cap, run_cap, run_manifest=None):
        money(monthly_cap)
        money(run_cap)
        with self.transaction():
            if run_manifest is not None:
                self.db.execute("INSERT INTO runs VALUES (?,?,?,0)",
                                (run_id, encode(run_manifest), encode(run_manifest["initial_state"])))
            row = self.db.execute("SELECT manifest FROM runs WHERE run_id=?", (run_id,)).fetchone()
            if row is None:
                raise ValueError("Unknown run")
            mode = accounting_mode(json.loads(row[0]))
            monthly_id, run_budget = f"month:{mode}:{month}", f"run:{mode}:{run_id}"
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

    def _balances(self, run_id, exclude=None):
        config = self.db.execute("SELECT * FROM inference_runs WHERE run_id=?", (run_id,)).fetchone()
        if config is None:
            raise ValueError("Inference budgets not configured")
        result = {}
        for field in ("month_budget", "run_budget"):
            # Aggregate indexed scalar accounting fields; never fetch request/response payloads.
            totals = self.db.execute(f"""SELECT COALESCE(SUM(a.actual),0) actual,
                COALESCE(SUM(CASE WHEN a.status IN ('prepared','dispatched') THEN a.reserve ELSE 0 END),0) reserved,
                COALESCE(MAX(a.status IN ('dispatched','overrun') OR a.pause_reason IS NOT NULL),0) paused
                FROM inference_runs r JOIN inference_attempts a USING(run_id)
                WHERE r.{field}=? AND (? IS NULL OR a.attempt_id!=?)""",
                (config[field], exclude, exclude)).fetchone()
            cap = self.db.execute("SELECT cap FROM inference_budgets WHERE budget_id=?", (config[field],)).fetchone()[0]
            result[field] = {"cap": cap, "actual": totals["actual"], "reserved": totals["reserved"],
                             "available": cap - totals["actual"] - totals["reserved"], "paused": bool(totals["paused"])}
        return result

    def _admit(self, run_id, reserve, exclude=None):
        for balance in self._balances(run_id, exclude).values():
            if balance["paused"]:
                raise Paused("Unresolved dispatch or billing verification blocks this budget")
            if reserve > balance["available"]:
                raise Paused("Insufficient budget")

    def prepare(self, attempt_id, run_id, decision_id, request, reserve):
        money(reserve)
        if type(decision_id) is not int or decision_id < 1:
            raise ValueError("decision_id must be positive")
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
        """Save known billing independently of action validity or complete verification."""
        if result.cost_microdollars is not None:
            money(result.cost_microdollars)
        reason = result.metadata.get("pause_reason")
        if result.cost_microdollars is None or not result.provider_request_id:
            reason = reason or "Missing billed cost or provider receipt; reconciliation required"
        response = encode({"proposal": result.proposal, "usage": result.usage,
                           "provider_request_id": result.provider_request_id,
                           "metadata": {**result.metadata, **({"pause_reason": reason} if reason else {})}})
        with self.transaction():
            row = self.attempt(attempt_id)
            if row["status"] != "dispatched":
                raise ValueError("Only dispatched attempts can be settled")
            if result.cost_microdollars is None:
                status = "dispatched"
            else:
                status = "overrun" if result.cost_microdollars > row["reserve"] else "settled"
            self.db.execute("UPDATE inference_attempts SET status=?,response=?,actual=?,latency_ms=?,pause_reason=? WHERE attempt_id=?",
                            (status, response, result.cost_microdollars, latency_ms, reason, attempt_id))
            self._event(attempt_id, status if status != "dispatched" else "response_unverified",
                        {"actual_microdollars": result.cost_microdollars, "evidence": evidence})

    def execute(self, attempt_id, provider: Callable, fault=lambda boundary: None):
        with self.transaction():
            row = self.attempt(attempt_id)
            if row["status"] == "settled":
                if row["pause_reason"]:
                    raise Paused(row["pause_reason"])
                return json.loads(row["response"])
            recovering_receipt = (row["status"] == "dispatched" and row["received_evidence"] is not None
                                  and row["response"] is None)
            if not recovering_receipt:
                if row["status"] != "prepared":
                    raise Paused("Potentially billed request cannot be automatically resent")
                self._admit(row["run_id"], row["reserve"], exclude=attempt_id)
                self.db.execute("UPDATE inference_attempts SET status='dispatched' WHERE attempt_id=?", (attempt_id,))
                self._event(attempt_id, "dispatch_marked", {})
        start = monotonic()
        if recovering_receipt:
            result = ReceivedResponse(json.loads(row["received_evidence"]))
        else:
            fault("after_dispatch_marker")
            try:
                result = provider(json.loads(row["request"]))
            except Exception as error:
                with self.transaction():
                    self._event(attempt_id, "dispatch_failed", {"error_type": type(error).__name__})
                raise
            # Preserve received evidence before any provider-specific interpretation.
            if isinstance(result, ReceivedResponse):
                with self.transaction():
                    self.db.execute("UPDATE inference_attempts SET received_evidence=? WHERE attempt_id=?",
                                    (encode(result.evidence), attempt_id))
                    self._event(attempt_id, "response_received", {})
                fault("after_receipt")
            fault("after_provider_response")
        if isinstance(result, ReceivedResponse):
            normalize = getattr(provider, "normalize_response", None)
            if not callable(normalize):
                raise Paused("Response evidence saved; adapter has no response normalizer")
            result = normalize(result.evidence)
        self.settle(attempt_id, result, None if recovering_receipt else (monotonic() - start) * 1000)
        fault("after_settlement")
        row = self.attempt(attempt_id)
        if row["status"] == "overrun":
            raise Paused("Actual billing exceeded reservation; recorded and paused")
        if row["pause_reason"] or row["status"] != "settled":
            raise Paused(row["pause_reason"] or "Response requires reconciliation")
        return json.loads(row["response"])

    def budget_status(self, run_id):
        with self.transaction():
            return self._balances(run_id)

    def revalidate_routing(self, attempt_id, provider):
        """Operator-only recheck of a known billed routing pause; never dispatch."""
        original = self.attempt(attempt_id)
        reason = "Missing or unexpected routing evidence, fallback or request transformation"
        if original["status"] != "settled" or original["actual"] is None or original["pause_reason"] != reason or not original["received_evidence"]:
            raise ValueError("Only a settled routing pause with saved evidence can be rechecked")
        previous_profile = json.loads(self.db.execute("SELECT manifest FROM runs WHERE run_id=?", (original["run_id"],)).fetchone()[0])
        new_profile = provider.manifest()
        changed_identity = {"adapter_version", "routing_model_ids", "routing_identity_source"}
        if previous_profile != new_profile:
            if (previous_profile.get("adapter_version") != "openrouter-v2"
                    or new_profile.get("adapter_version") != "openrouter-v3"
                    or {k: v for k, v in previous_profile.items() if k not in changed_identity}
                    != {k: v for k, v in new_profile.items() if k not in changed_identity}):
                raise ValueError("Routing recheck cannot change the original run settings")
        result = provider.normalize_response(json.loads(original["received_evidence"]))
        if result.metadata.get("pause_reason"):
            raise Paused(result.metadata["pause_reason"])
        previous_response = json.loads(original["response"])
        if (result.cost_microdollars != original["actual"]
                or result.provider_request_id != previous_response["provider_request_id"]
                or result.proposal != previous_response["proposal"]
                or result.usage != previous_response["usage"]):
            raise ValueError("Routing recheck cannot change billing, receipt, usage or proposal")
        response = encode({"proposal": result.proposal, "usage": result.usage,
                           "provider_request_id": result.provider_request_id, "metadata": result.metadata})
        with self.transaction():
            current_profile = json.loads(self.db.execute("SELECT manifest FROM runs WHERE run_id=?", (original["run_id"],)).fetchone()[0])
            if self.attempt(attempt_id) != original or current_profile != previous_profile:
                raise ValueError("Attempt or run changed during recheck")
            self.db.execute("UPDATE inference_attempts SET response=?,pause_reason=NULL WHERE attempt_id=?", (response, attempt_id))
            self.db.execute("UPDATE runs SET manifest=? WHERE run_id=?", (encode(new_profile), original["run_id"]))
            self._event(attempt_id, "routing_revalidated", {"source": "explicit_operator_recheck",
                "previous_response": previous_response, "previous_profile": previous_profile, "new_profile": new_profile})
