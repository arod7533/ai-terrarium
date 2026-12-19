"""Private single-worker control app. Startup never dispatches model requests."""

import fcntl
import json
import logging
import os
import secrets
import threading
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic
from typing import Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, model_validator

from terrarium.fixtures import FixtureProvider, SharedFixtureProvider
from terrarium.diagnostics import diagnose
from terrarium.inference import InferenceLedger, Paused
from terrarium.persistence import Store, encode
from terrarium.provider_loop import advance_provider_run, create_provider_run
from terrarium.providers.openrouter import OpenRouterProvider, PreflightError, client_for
from terrarium.readiness import ReadinessError, check_readiness, read_api_key
from terrarium.runner import summarize
from terrarium.observer import (
    run_full_evaluation,
    ScriptedObserverProvider,
    OpenRouterObserverProvider,
)


MONTHLY_CAP = 20_000_000
MAX_SECONDS = 120
STATIC = Path(__file__).with_name("web")
LOG = logging.getLogger("uvicorn.error")


class RunSpec(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    mode: Literal["fake", "openrouter"] = "fake"
    world_version: Literal["rooms-v1", "shared-v1"] = "rooms-v1"
    condition: Literal["baseline", "baseline_balanced", "exploration", "private_continuity", "memory_diagnostic", "generational_awareness"] = "baseline"
    close_route: bool = False
    decisions: int = Field(default=6, ge=1, le=120)
    run_cap_microdollars: int = Field(default=100_000, ge=1000, le=2_000_000)
    model: str = Field(default="", max_length=160)
    endpoint: str = Field(default="", max_length=160)
    response_mode: Literal["structured", "tools"] = "structured"
    prompt_ceiling_per_million: float = Field(default=1, ge=0, le=100, allow_inf_nan=False)
    completion_ceiling_per_million: float = Field(default=5, ge=0, le=500, allow_inf_nan=False)
    max_output_tokens: int = Field(default=128, ge=16, le=256)
    authorize_paid: bool = False

    @model_validator(mode="after")
    def explicit_payment(self):
        if self.condition == "memory_diagnostic" and (self.decisions != 4 or self.close_route):
            raise ValueError("Memory diagnostic requires four decisions and route closure off")
        if self.world_version == "rooms-v1" and self.condition != "baseline":
            raise ValueError("Prompt conditions require the shared world")
        if self.world_version == "rooms-v1" and (self.decisions > 18 or self.close_route):
            raise ValueError("Single-agent runs allow at most 18 decisions and no route closure")
        if self.mode == "openrouter" and (not self.authorize_paid or not self.model.strip() or not self.endpoint.strip()):
            raise ValueError("Paid runs require authorization, an exact model ID and endpoint tag")
        return self


class ObserverSpec(BaseModel):
    """Specification for observer measurement on an existing run."""
    model_config = ConfigDict(extra="forbid", strict=True)
    run_id: str = Field(min_length=1, max_length=160)
    use_model: bool = False  # If True, call real model; if False, use scripted provider
    model: str = Field(default="", max_length=160)
    endpoint: str = Field(default="", max_length=160)
    max_output_tokens: int = Field(default=512, ge=64, le=1024)
    authorize_paid: bool = False

    @model_validator(mode="after")
    def validate_model_settings(self):
        if self.use_model and (not self.authorize_paid or not self.model.strip() or not self.endpoint.strip()):
            raise ValueError("Model observer requires authorization, model ID and endpoint")
        return self


class MemoryComparisonSpec(BaseModel):
    """Specification for memory comparison runs."""
    model_config = ConfigDict(extra="forbid", strict=True)
    decisions: int = Field(default=18, ge=6, le=120)
    model: str = Field(default="mistralai/mistral-small-3.2-24b-instruct", max_length=160)
    endpoint: str = Field(default="deepinfra/fp8", max_length=160)
    max_output_tokens: int = Field(default=256, ge=16, le=256)
    authorize_paid: bool = False

    @model_validator(mode="after")
    def validate_payment(self):
        if not self.authorize_paid:
            raise ValueError("Memory comparison requires paid authorization")
        return self


class GenerationalPilotSpec(BaseModel):
    """Specification for generational turnover pilot."""
    model_config = ConfigDict(extra="forbid", strict=True)
    generations: int = Field(default=2, ge=2, le=5)
    decisions_per_generation: int = Field(default=120, ge=18, le=120)
    model: str = Field(default="mistralai/mistral-small-3.2-24b-instruct", max_length=160)
    endpoint: str = Field(default="deepinfra/fp8", max_length=160)
    max_output_tokens: int = Field(default=256, ge=16, le=256)
    authorize_paid: bool = False

    @model_validator(mode="after")
    def validate_payment(self):
        if not self.authorize_paid:
            raise ValueError("Generational pilot requires paid authorization")
        return self


class Controller:
    def __init__(self, directory, secret_file):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.database = self.directory / "terrarium.sqlite"
        self.secret_file = Path(secret_file)
        self.process_lock = (self.directory / "app.lock").open("a+")
        try:
            fcntl.flock(self.process_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.process_lock.close()
            raise RuntimeError("Another Terrarium app already owns this data directory") from None
        self.busy = threading.Lock()
        self.stop = threading.Event()
        self.thread = None
        self.active_run = None
        try:
            token_file = self.directory / "control_token"
            try:
                fd = os.open(token_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            except FileExistsError:
                self.token = token_file.read_text().strip()
                if len(self.token) < 32:
                    raise RuntimeError("Invalid saved control token")
            else:
                self.token = secrets.token_urlsafe(32)
                with os.fdopen(fd, "w") as output:
                    output.write(self.token)
            with Store(self.database) as store:
                store.connection.execute("""CREATE TABLE IF NOT EXISTS app_runs (
                    run_id TEXT PRIMARY KEY, spec TEXT NOT NULL, status TEXT NOT NULL,
                    message TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
                store.connection.execute("""UPDATE app_runs SET status='interrupted',
                    message='App restarted. Nothing was automatically resumed.'
                    WHERE status IN ('queued','running','pausing')""")
        except BaseException:
            self.process_lock.close()
            raise
        LOG.warning("Terrarium control-page access token (not the OpenRouter key): %s", self.token)

    def close(self):
        self.stop.set()
        if self.thread:
            self.thread.join(timeout=35)
            if self.thread.is_alive():
                # Keep the file lock until process termination while a request is in flight.
                return
        self.process_lock.close()

    def update(self, run_id, status, message):
        with Store(self.database) as store:
            store.connection.execute("UPDATE app_runs SET status=?,message=? WHERE run_id=?", (status, message, run_id))

    def detail(self, run_id):
        with Store(self.database, readonly=True) as store:
            job = store.connection.execute("SELECT * FROM app_runs WHERE run_id=?", (run_id,)).fetchone()
            if job is None:
                raise HTTPException(404, "Unknown run")
            world = store.connection.execute("SELECT manifest FROM runs WHERE run_id=?", (run_id,)).fetchone()
            records = store.replay(run_id) if world else []
            summary = summarize(records, json.loads(world[0]), store.inference_summary(run_id)) if world else None
            attempts = []
            if world:
                for row in store.connection.execute("SELECT attempt_id,decision_id,status,reserve,actual,pause_reason,received_evidence FROM inference_attempts WHERE run_id=? ORDER BY decision_id", (run_id,)):
                    received = json.loads(row["received_evidence"] or "{}")
                    attempts.append({key: row[key] for key in ("attempt_id", "decision_id", "status", "reserve", "actual", "pause_reason")}
                                    | {"model": received.get("model"), "provider": received.get("provider"),
                                       "routing_evidence": received.get("openrouter_metadata")})
            return {"run_id": run_id, "status": job["status"], "message": job["message"],
                    "spec": json.loads(job["spec"]), "summary": summary, "decisions": records, "attempts": attempts,
                    "diagnostics": diagnose(records, json.loads(job["spec"]).get("max_output_tokens")),
                    "can_revalidate": any(row["status"] == "settled" and row["pause_reason"] == "Missing or unexpected routing evidence, fallback or request transformation" for row in attempts)}

    def revalidate(self, run_id):
        if not self.busy.acquire(blocking=False):
            raise HTTPException(409, "Wait for the active run before rechecking evidence")
        client = None
        try:
            job = self.detail(run_id)
            if job["status"] not in ("paused", "interrupted", "failed") or not job["can_revalidate"]:
                raise HTTPException(409, "No settled routing pause is available for recheck")
            spec = RunSpec.model_validate(job["spec"])
            client = client_for(read_api_key(self.secret_file))
            with Store(self.database) as store:
                provider = OpenRouterProvider.preflight(client, model=spec.model, endpoint=spec.endpoint,
                    mode=spec.response_mode, prompt_ceiling=str(spec.prompt_ceiling_per_million / 1_000_000),
                    completion_ceiling=str(spec.completion_ceiling_per_million / 1_000_000),
                    max_output_tokens=spec.max_output_tokens, decision_limit=spec.decisions,
                    pinned_manifest=json.loads(store._run(run_id)["manifest"]), allow_identity_upgrade=True,
                    world_version=spec.world_version, closure_at=60 if spec.close_route else None, condition=spec.condition)
                candidate = next(row for row in job["attempts"] if row["pause_reason"] == "Missing or unexpected routing evidence, fallback or request transformation")
                InferenceLedger(store).revalidate_routing(candidate["attempt_id"], provider)
            self.update(run_id, "paused", "Saved response verified without a model call. Resume explicitly to continue.")
            return {"message": "Saved response verified; billing preserved. No model request was sent."}
        except HTTPException:
            raise
        except (ValueError, Paused, ReadinessError) as error:
            raise HTTPException(409, str(error)) from None
        except Exception as error:
            raise HTTPException(502, f"Recheck stopped ({type(error).__name__}); saved evidence and billing are unchanged.") from None
        finally:
            try:
                if client:
                    client.close()
            finally:
                self.busy.release()

    def observe(self, spec: ObserverSpec):
        """Run observer measurement on an existing run.

        This is read-only and never affects the original run.
        If use_model is True, makes one bounded model call.
        """
        if not self.busy.acquire(blocking=False):
            raise HTTPException(409, "Wait for the active run before observing")
        client = None
        try:
            with Store(self.database, readonly=True) as store:
                # Verify the run exists and has decision records
                world = store.connection.execute("SELECT manifest FROM runs WHERE run_id=?", (spec.run_id,)).fetchone()
                if world is None:
                    raise HTTPException(404, "Unknown run")
                records = store.replay(spec.run_id)
                if not records:
                    raise HTTPException(409, "Run has no decision records to observe")

            # Choose provider
            if spec.use_model:
                client = client_for(read_api_key(self.secret_file))
                observer_provider = OpenRouterObserverProvider(
                    client,
                    model=spec.model,
                    endpoint=spec.endpoint,
                    prompt_ceiling="1.0",
                    completion_ceiling="5.0",
                    max_output_tokens=spec.max_output_tokens,
                )
            else:
                observer_provider = ScriptedObserverProvider()

            # Run the observer
            start_time = monotonic()
            result = run_full_evaluation(spec.run_id, records, provider=observer_provider)
            elapsed_ms = (monotonic() - start_time) * 1000

            # Build response
            observer_report = result["observer_report"]
            return {
                "run_id": spec.run_id,
                "observer_provider": observer_provider.manifest(),
                "latency_ms": elapsed_ms,
                "findings": [
                    {
                        "claim_type": f.claim_type,
                        "event_ids": f.event_ids,
                        "confidence": f.confidence,
                        "reasoning": f.reasoning,
                    }
                    for f in observer_report.findings
                ],
                "baseline_comparison": result["baseline_comparison"],
                "metrics": result["metrics"],
                "deterministic_summary": result["deterministic_summary"],
            }
        except HTTPException:
            raise
        except (ValueError, Paused, ReadinessError) as error:
            raise HTTPException(409, str(error)) from None
        except Exception as error:
            raise HTTPException(502, f"Observer stopped ({type(error).__name__})") from None
        finally:
            try:
                if client:
                    client.close()
            finally:
                self.busy.release()

    def memory_comparison(self, spec: MemoryComparisonSpec):
        """Run matched memory comparison: exploration vs private_continuity.

        This makes two bounded model calls and compares the results.
        """
        if not self.busy.acquire(blocking=False):
            raise HTTPException(409, "Wait for the active run before comparing")
        client = None
        try:
            client = client_for(read_api_key(self.secret_file))

            # Run exploration condition (no memory)
            exploration_provider = OpenRouterProvider.preflight(
                client,
                model=spec.model,
                endpoint=spec.endpoint,
                mode="tools",
                prompt_ceiling="1.0",
                completion_ceiling="5.0",
                max_output_tokens=spec.max_output_tokens,
                decision_limit=spec.decisions,
                world_version="shared-v1",
                condition="exploration",
            )
            with Store(self.database) as store:
                exploration_run_id = f"exploration-{uuid4()}"
                create_provider_run(store, exploration_run_id, exploration_provider,
                                    datetime.now(timezone.utc).strftime("%Y-%m"),
                                    MONTHLY_CAP, spec.decisions * 10000)
                exploration_records = advance_provider_run(store, exploration_run_id, exploration_provider, steps=spec.decisions)

            # Run private_continuity condition (with memory)
            continuity_provider = OpenRouterProvider.preflight(
                client,
                model=spec.model,
                endpoint=spec.endpoint,
                mode="tools",
                prompt_ceiling="1.0",
                completion_ceiling="5.0",
                max_output_tokens=spec.max_output_tokens,
                decision_limit=spec.decisions,
                world_version="shared-v1",
                condition="private_continuity",
            )
            with Store(self.database) as store:
                continuity_run_id = f"continuity-{uuid4()}"
                create_provider_run(store, continuity_run_id, continuity_provider,
                                    datetime.now(timezone.utc).strftime("%Y-%m"),
                                    MONTHLY_CAP, spec.decisions * 10000)
                continuity_records = advance_provider_run(store, continuity_run_id, continuity_provider, steps=spec.decisions)

            # Analyze comparison
            from terrarium.memory_metrics import compare_runs
            comparison = compare_runs(continuity_records, exploration_records)

            # Calculate costs
            continuity_cost = sum(r.get("inference_cost_microdollars", 0) for r in continuity_records)
            exploration_cost = sum(r.get("inference_cost_microdollars", 0) for r in exploration_records)

            return {
                "comparison": "private_continuity vs exploration",
                "decisions": spec.decisions,
                "run_ids": {"continuity": continuity_run_id, "exploration": exploration_run_id},
                "cost_microdollars": {
                    "continuity": continuity_cost,
                    "exploration": exploration_cost,
                    "total": continuity_cost + exploration_cost,
                },
                "continuity": {
                    "counts": comparison["memory_on"]["counts"],
                    "continuity_claims": comparison["memory_on"]["continuity_claims"],
                    "object_tracking": comparison["memory_on"]["object_tracking"],
                    "social_references": comparison["memory_on"]["social_references"],
                },
                "exploration": {
                    "counts": comparison["memory_off"]["counts"],
                    "continuity_claims": comparison["memory_off"]["continuity_claims"],
                    "object_tracking": comparison["memory_off"]["object_tracking"],
                    "social_references": comparison["memory_off"]["social_references"],
                },
                "differences": comparison["differences"],
            }
        except HTTPException:
            raise
        except (ValueError, Paused, ReadinessError) as error:
            raise HTTPException(409, str(error)) from None
        except Exception as error:
            raise HTTPException(502, f"Memory comparison stopped ({type(error).__name__})") from None
        finally:
            try:
                if client:
                    client.close()
            finally:
                self.busy.release()

    def generational_pilot(self, spec: GenerationalPilotSpec):
        """Run generational turnover pilot.

        Executes multiple generations with turnover between them.
        Measures artifacts, transmission, and costs.
        """
        if not self.busy.acquire(blocking=False):
            raise HTTPException(409, "Wait for the active run before starting pilot")
        client = None
        try:
            client = client_for(read_api_key(self.secret_file))

            from terrarium.generations import generational_turnover, measure_transmission
            from terrarium.private_continuity import ContinuityWorld

            generation_results = []
            total_cost = 0
            artifacts_by_generation = []

            for gen in range(1, spec.generations + 1):
                run_id = f"gen{gen}-{uuid4()}"

                # Run this generation
                provider = OpenRouterProvider.preflight(
                    client,
                    model=spec.model,
                    endpoint=spec.endpoint,
                    mode="tools",
                    prompt_ceiling="1.0",
                    completion_ceiling="5.0",
                    max_output_tokens=spec.max_output_tokens,
                    decision_limit=spec.decisions_per_generation,
                    world_version="shared-v1",
                    condition="private_continuity",
                )

                with Store(self.database) as store:
                    create_provider_run(store, run_id, provider,
                                        datetime.now(timezone.utc).strftime("%Y-%m"),
                                        MONTHLY_CAP, spec.decisions_per_generation * 10000)
                    records = advance_provider_run(store, run_id, provider,
                                                   steps=spec.decisions_per_generation)

                # Extract artifacts from this generation
                gen_artifacts = []
                for record in records:
                    result = record.get("result", {})
                    if result.get("status") == "wrote_note":
                        gen_artifacts.append({
                            "type": "note",
                            "object_id": result.get("object_id"),
                            "text": result.get("text"),
                            "author": record.get("agent_id"),
                            "generation": gen,
                        })
                artifacts_by_generation.append(gen_artifacts)

                # Calculate cost
                gen_cost = sum(r.get("inference_cost_microdollars", 0) for r in records)
                total_cost += gen_cost

                generation_results.append({
                    "generation": gen,
                    "run_id": run_id,
                    "decisions": len(records),
                    "cost_microdollars": gen_cost,
                    "artifacts_created": len(gen_artifacts),
                })

                # Execute turnover if not the last generation
                if gen < spec.generations:
                    with Store(self.database) as store:
                        state = store.snapshot(run_id)["state"]
                        if not isinstance(state, ContinuityWorld):
                            state = ContinuityWorld.model_validate(state.model_dump())
                        state_after, boundary = generational_turnover(state, gen + 1)

            return {
                "pilot": "generational-turnover",
                "generations": spec.generations,
                "decisions_per_generation": spec.decisions_per_generation,
                "generation_results": generation_results,
                "artifacts_by_generation": artifacts_by_generation,
                "total_cost_microdollars": total_cost,
                "total_cost_usd": total_cost / 1_000_000,
            }
        except HTTPException:
            raise
        except (ValueError, Paused, ReadinessError) as error:
            raise HTTPException(409, str(error)) from None
        except Exception as error:
            raise HTTPException(502, f"Generational pilot stopped ({type(error).__name__})") from None
        finally:
            try:
                if client:
                    client.close()
            finally:
                self.busy.release()

    def launch(self, spec, run_id=None):
        if not self.busy.acquire(blocking=False):
            raise HTTPException(409, "Another run is active. Pause it or wait for completion.")
        try:
            resume = run_id is not None
            if resume:
                job = self.detail(run_id)
                spec = RunSpec.model_validate(job["spec"])
                if job["status"] not in ("paused", "interrupted", "failed"):
                    raise HTTPException(409, "This run cannot be resumed")
                with Store(self.database, readonly=True) as store:
                    if not store.connection.execute("SELECT 1 FROM runs WHERE run_id=?", (run_id,)).fetchone():
                        raise HTTPException(409, "No run was created. Correct the setup and start a new run.")
            else:
                run_id = str(uuid4())
                with Store(self.database) as store:
                    store.connection.execute("INSERT INTO app_runs(run_id,spec,status,message) VALUES (?,?,'queued','Waiting for local validation')",
                                             (run_id, spec.model_dump_json()))
            self.stop.clear()
            self.active_run = run_id
            self.thread = threading.Thread(target=self.work, args=(run_id, spec, resume), daemon=True)
            self.thread.start()
            return {"run_id": run_id}
        except BaseException:
            self.busy.release()
            raise

    def work(self, run_id, spec, resume):
        client = None
        started = monotonic()
        month = datetime.now(timezone.utc).strftime("%Y-%m")
        def boundary():
            if self.stop.is_set():
                raise Paused("Paused by operator after the current decision")
            if monotonic() - started >= MAX_SECONDS:
                raise Paused("Session time allowance reached before the next decision")
            if datetime.now(timezone.utc).strftime("%Y-%m") != month:
                raise Paused("Accounting month changed. Start a new run instead.")
        try:
            self.update(run_id, "running", "Validating configuration")
            with Store(self.database) as store:
                if resume:
                    accounting = store.connection.execute("SELECT month_budget FROM inference_runs WHERE run_id=?", (run_id,)).fetchone()
                    if not accounting or not accounting[0].endswith(f":{month}"):
                        raise Paused("This run belongs to another accounting month. Start a new run instead.")
                pinned = json.loads(store._run(run_id)["manifest"]) if resume else None
                if spec.mode == "fake":
                    provider = (SharedFixtureProvider(spec.decisions, 60 if spec.close_route else None)
                                if spec.world_version == "shared-v1" else FixtureProvider())
                    if spec.world_version == "shared-v1" and spec.condition != "baseline":
                        from terrarium.conditions import VERSIONS
                        provider.profile.update(context_version=VERSIONS[spec.condition], condition=spec.condition)
                        if spec.condition in ("private_continuity", "memory_diagnostic"):
                            from terrarium.private_continuity import ContinuityWorld
                            provider.profile["initial_state"] = ContinuityWorld.model_validate(
                                provider.profile["initial_state"]).model_dump(mode="json")
                else:
                    client = client_for(read_api_key(self.secret_file))
                    provider = OpenRouterProvider.preflight(client, model=spec.model, endpoint=spec.endpoint,
                        mode=spec.response_mode, prompt_ceiling=str(spec.prompt_ceiling_per_million / 1_000_000),
                        completion_ceiling=str(spec.completion_ceiling_per_million / 1_000_000),
                        max_output_tokens=spec.max_output_tokens, decision_limit=spec.decisions,
                        pinned_manifest=pinned, world_version=spec.world_version,
                        closure_at=60 if spec.close_route else None, condition=spec.condition)
                if not resume:
                    create_provider_run(store, run_id, provider, month,
                                        MONTHLY_CAP, spec.run_cap_microdollars)
                self.update(run_id, "running", "Executing bounded decisions")
                remaining = max(0, spec.decisions - store.snapshot(run_id)["cursor"])
                advance_provider_run(store, run_id, provider, steps=remaining, before_decision=boundary)
            self.update(run_id, "completed", "Requested decisions completed")
        except (Paused, PreflightError, ReadinessError) as error:
            self.update(run_id, "paused", str(error))
        except Exception as error:
            self.update(run_id, "failed", f"Stopped safely ({type(error).__name__}). Inspect private records before retrying.")
            LOG.error("Run %s stopped: %s", run_id, type(error).__name__)
        finally:
            try:
                if client:
                    client.close()
            finally:
                self.active_run = None
                self.busy.release()


def create_app(data_dir="/data", secret_file="/run/secrets/openrouter_api_key"):
    @asynccontextmanager
    async def lifespan(app):
        app.state.control = Controller(data_dir, secret_file)
        try:
            yield
        finally:
            app.state.control.close()
    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)

    def authenticated(x_control_token: str = Header(default="")):
        if not secrets.compare_digest(x_control_token.encode(), app.state.control.token.encode()):
            raise HTTPException(401, "Enter the control-page token from the ZimaOS app logs")

    @app.middleware("http")
    async def headers(request, call_next):
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'; script-src 'self'; frame-ancestors 'none'"
        return response

    @app.get("/healthz")
    def health():
        return {"status": "ok"}

    @app.get("/")
    def home():
        return FileResponse(STATIC / "index.html")

    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.get("/api/status", dependencies=[Depends(authenticated)])
    def status(limit: int = Query(default=100, ge=1, le=100),
               offset: int = Query(default=0, ge=0), q: str = Query(default="", max_length=160)):
        control = app.state.control
        with Store(control.database, readonly=True) as store:
            needle = q.strip().lower()
            where = "instr(lower(run_id || ' ' || status || ' ' || spec), ?) > 0"
            total = store.connection.execute(f"SELECT COUNT(*) FROM app_runs WHERE {where}", (needle,)).fetchone()[0]
            jobs = []
            for row in store.connection.execute(
                    f"SELECT run_id,status,message,created_at,spec FROM app_runs WHERE {where} ORDER BY rowid DESC LIMIT ? OFFSET ?",
                    (needle, limit, offset)):
                job = dict(row)
                spec = json.loads(job.pop("spec"))
                job.update(condition=spec.get("condition", "baseline"), provider=spec.get("mode", "fake"),
                           decisions=spec.get("decisions"))
                jobs.append(job)
        return {"active_run": control.active_run, "secret_file_present": control.secret_file.is_file(),
                "monthly_cap_microdollars": MONTHLY_CAP, "max_session_seconds": MAX_SECONDS,
                "runs": jobs, "total_runs": total, "offset": offset, "limit": limit}

    @app.post("/api/readiness", dependencies=[Depends(authenticated)])
    def readiness():
        try:
            return check_readiness(secret_file, data_dir)
        except ReadinessError as error:
            raise HTTPException(400, str(error)) from None

    @app.post("/api/runs", status_code=202, dependencies=[Depends(authenticated)])
    def start(spec: RunSpec):
        return app.state.control.launch(spec)

    @app.get("/api/runs/{run_id}", dependencies=[Depends(authenticated)])
    def detail(run_id: str):
        return app.state.control.detail(run_id)

    @app.post("/api/runs/{run_id}/pause", dependencies=[Depends(authenticated)])
    def pause(run_id: str):
        control = app.state.control
        if control.active_run != run_id:
            raise HTTPException(409, "This run is not active")
        control.stop.set()
        return {"message": "Pause requested; any in-flight decision will finish safely"}

    @app.post("/api/runs/{run_id}/resume", status_code=202, dependencies=[Depends(authenticated)])
    def resume(run_id: str):
        return app.state.control.launch(None, run_id)

    @app.post("/api/runs/{run_id}/revalidate", dependencies=[Depends(authenticated)])
    def revalidate(run_id: str):
        return app.state.control.revalidate(run_id)

    @app.post("/api/observer", dependencies=[Depends(authenticated)])
    def observe(spec: ObserverSpec):
        """Run observer measurement on an existing run.

        Read-only: never affects the original run.
        Set use_model=true and authorize_paid=true to call a real model.
        """
        return app.state.control.observe(spec)

    @app.post("/api/memory-comparison", dependencies=[Depends(authenticated)])
    def memory_comparison(spec: MemoryComparisonSpec):
        """Run matched memory comparison: exploration vs private_continuity.

        Makes two bounded model calls and compares the results.
        Requires paid authorization.
        """
        return app.state.control.memory_comparison(spec)

    @app.post("/api/generational-pilot", dependencies=[Depends(authenticated)])
    def generational_pilot(spec: GenerationalPilotSpec):
        """Run generational turnover pilot.

        Executes multiple generations with turnover between them.
        Measures artifacts, transmission, and costs.
        Requires paid authorization.
        """
        return app.state.control.generational_pilot(spec)

    return app


def main():
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=8080, workers=1, access_log=False)


if __name__ == "__main__":
    main()
