import json
import threading
from time import monotonic, sleep

import httpx
import pytest
from fastapi.testclient import TestClient

from terrarium.dashboard import Controller, create_app
from terrarium.persistence import Store
from terrarium.providers.openrouter import client_for


def wait_for(client, headers, run_id, status=None):
    deadline = monotonic() + 10
    while monotonic() < deadline:
        result = client.get(f"/api/runs/{run_id}", headers=headers).json()
        if result["status"] == status or (status is None and result["status"] in ("completed", "failed", "paused")):
            return result
        sleep(0.01)
    pytest.fail(f"Run did not reach expected status: {result}")


def test_app_start_auth_and_offline_run_use_real_persistence(tmp_path):
    secret = tmp_path / "key"
    secret.write_text("fixture-openrouter-secret-not-real")
    data = tmp_path / "data"
    app = create_app(data, secret)
    with TestClient(app) as client:
        assert client.get("/").status_code == 200
        assert client.get("/static/app.js").status_code == 200
        assert client.get("/healthz").json() == {"status": "ok"}
        assert client.get("/api/status").status_code == 401
        assert client.post("/api/runs", json={"mode": "fake"}).status_code == 401
        headers = {"X-Control-Token": app.state.control.token}
        assert client.get("/api/status", headers=headers).json()["runs"] == []
        result = client.post("/api/readiness", headers=headers).json()
        assert result["network_requests"] == 0
        assert result["key_validated_with_provider"] is False
        submitted = client.post("/api/runs", headers=headers, json={"mode": "fake", "decisions": 6})
        assert submitted.status_code == 202
        run_id = submitted.json()["run_id"]
        run = wait_for(client, headers, run_id)
        assert run["status"] == "completed"
        assert len(run["decisions"]) == 6
        assert run["summary"]["inference_cost_microdollars"] == 180
        assert run["summary"]["model_calls"] == 0
        assert secret.read_text() not in json.dumps(run)
    with TestClient(create_app(data, secret)) as client:
        headers = {"X-Control-Token": app.state.control.token}
        runs = client.get("/api/status", headers=headers).json()["runs"]
        assert runs[0]["status"] == "completed"
        assert client.get(f"/api/runs/{run_id}", headers=headers).json()["summary"]["decisions"] == 6


def test_startup_marks_interrupted_runs_and_never_dispatches(tmp_path, monkeypatch):
    data = tmp_path / "data"
    controller = Controller(data, tmp_path / "missing-key")
    with Store(controller.database) as store:
        store.connection.execute("INSERT INTO app_runs(run_id,spec,status,message) VALUES ('interrupted','{}','running','old')")
    controller.close()
    def forbidden(*args, **kwargs):
        pytest.fail("App startup contacted a provider")
    monkeypatch.setattr("terrarium.dashboard.client_for", forbidden)
    with TestClient(create_app(data, tmp_path / "missing-key")) as client:
        headers = {"X-Control-Token": (data / "control_token").read_text()}
        state = client.get("/api/status", headers=headers).json()
        assert state["active_run"] is None
        assert state["runs"][0]["status"] == "interrupted"


@pytest.mark.parametrize("body", [
    {"mode": "openrouter", "model": "example/model", "endpoint": "example"},
    {"mode": "fake", "decisions": 19}, {"mode": "fake", "run_cap_microdollars": 2000001},
    {"mode": "fake", "max_output_tokens": 257}, {"mode": "fake", "arbitrary_tool": "shell"},
])
def test_invalid_or_unauthorized_paid_runs_are_rejected_before_worker(tmp_path, body):
    app = create_app(tmp_path / "data", tmp_path / "missing")
    with TestClient(app) as client:
        headers = {"X-Control-Token": app.state.control.token}
        assert client.post("/api/runs", headers=headers, json=body).status_code == 422
        assert client.get("/api/status", headers=headers).json()["runs"] == []


def test_one_app_process_per_data_directory(tmp_path):
    first = Controller(tmp_path, tmp_path / "missing")
    try:
        with pytest.raises(RuntimeError, match="already owns"):
            Controller(tmp_path, tmp_path / "missing")
    finally:
        first.close()


@pytest.mark.parametrize("world", ["rooms-v1", "shared-v1"])
def test_paid_controls_use_sdk_ledger_and_pause_after_inflight_decision(tmp_path, monkeypatch, world):
    from test_openrouter import CATALOG, MODEL, completion
    entered, release = threading.Event(), threading.Event()
    posts = []
    def handler(request):
        if request.method == "GET":
            return httpx.Response(200, json=CATALOG)
        posts.append(json.loads(request.content))
        entered.set()
        assert release.wait(5)
        result = completion('{"action":{"kind":"wait"}}') if world == "shared-v1" else completion()
        result["id"] = f"receipt-{len(posts)}"
        return httpx.Response(200, json=result)
    def make_client(key):
        assert key == "fixture-key-not-real"
        return client_for(key, httpx.Client(transport=httpx.MockTransport(handler)))
    monkeypatch.setattr("terrarium.dashboard.client_for", make_client)
    secret = tmp_path / "key"
    secret.write_text("fixture-key-not-real")
    app = create_app(tmp_path / "data", secret)
    with TestClient(app) as client:
        headers = {"X-Control-Token": app.state.control.token}
        submitted = client.post("/api/runs", headers=headers, json={
            "mode": "openrouter", "model": MODEL, "endpoint": "example/fp16", "world_version": world,
            "decisions": 2, "authorize_paid": True})
        assert submitted.status_code == 202
        run_id = submitted.json()["run_id"]
        assert entered.wait(5)
        assert client.post("/api/runs", headers=headers, json={"mode": "fake"}).status_code == 409
        assert client.post(f"/api/runs/{run_id}/pause", headers=headers).status_code == 200
        release.set()
        run = wait_for(client, headers, run_id, "paused")
        assert len(posts) == 1
        assert len(run["decisions"]) == 1
        assert run["summary"]["inference_cost_microdollars"] == 41
        assert "fixture-key-not-real" not in json.dumps(run)
        resumed = client.post(f"/api/runs/{run_id}/resume", headers=headers)
        assert resumed.status_code == 202
        run = wait_for(client, headers, run_id, "completed")
        assert len(posts) == 2
        assert run["summary"]["decisions"] == 2
        assert run["summary"]["inference_cost_microdollars"] == 82


def test_month_rollover_stops_before_another_dispatch(tmp_path, monkeypatch):
    from datetime import datetime, timezone
    from terrarium.fixtures import FixtureProvider
    clock = [datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)]
    class Clock:
        @staticmethod
        def now(tz):
            return clock[0]
    class RolloverProvider(FixtureProvider):
        def __call__(self, request):
            result = super().__call__(request)
            clock[0] = datetime(2027, 1, 1, tzinfo=timezone.utc)
            return result
    provider = RolloverProvider()
    monkeypatch.setattr("terrarium.dashboard.datetime", Clock)
    monkeypatch.setattr("terrarium.dashboard.FixtureProvider", lambda: provider)
    app = create_app(tmp_path / "data", tmp_path / "missing")
    with TestClient(app) as client:
        headers = {"X-Control-Token": app.state.control.token}
        run_id = client.post("/api/runs", headers=headers, json={"mode": "fake", "decisions": 2}).json()["run_id"]
        run = wait_for(client, headers, run_id, "paused")
        assert provider.calls == 1
        assert run["summary"]["decisions"] == 1
        assert "month changed" in run["message"]


def test_shared_dashboard_120_decisions_and_restart_without_key(tmp_path):
    data = tmp_path / "data"
    with TestClient(create_app(data, tmp_path / "missing")) as client:
        headers = {"X-Control-Token": (data / "control_token").read_text()}
        submitted = client.post("/api/runs", headers=headers, json={"mode": "fake",
            "world_version": "shared-v1", "decisions": 120, "close_route": True})
        assert submitted.status_code == 202
        run_id = submitted.json()["run_id"]
        result = wait_for(client, headers, run_id)
        assert result["status"] == "completed"
        assert result["summary"]["metrics"]["object_transfers"] == 1
        assert result["decisions"][-1]["state_after"]["cursor"] == 120
        assert result["decisions"][-1]["state_after"]["route_closed"] is True
    with TestClient(create_app(data, tmp_path / "missing")) as client:
        headers = {"X-Control-Token": (data / "control_token").read_text()}
        assert client.get("/api/status", headers=headers).json()["active_run"] is None
        restored = client.get(f"/api/runs/{run_id}", headers=headers).json()
        assert restored == result


def test_run_history_is_searchable_and_paged_without_hiding_old_runs(tmp_path):
    app = create_app(tmp_path / 'data', tmp_path / 'missing')
    with TestClient(app) as client:
        headers = {'X-Control-Token': app.state.control.token}
        with Store(app.state.control.database) as store:
            for i in range(105):
                spec = json.dumps({'mode': 'fake', 'condition': 'exploration' if i % 2 else 'baseline', 'decisions': 18})
                store.connection.execute("INSERT INTO app_runs(run_id,spec,status,message) VALUES (?,?,?,?)",
                    (f'run-{i:03}', spec, 'completed', 'Done'))
        page = client.get('/api/status?limit=8&offset=0', headers=headers).json()
        assert page['total_runs'] == 105
        assert len(page['runs']) == 8
        assert page['runs'][0]['run_id'] == 'run-104'
        assert page['runs'][1]['condition'] == 'exploration'
        oldest = client.get('/api/status?limit=8&offset=104', headers=headers).json()
        assert [r['run_id'] for r in oldest['runs']] == ['run-000']
        found = client.get('/api/status?q=EXPLORATION&limit=8', headers=headers).json()
        assert found['total_runs'] == 52
        assert all(r['condition'] == 'exploration' for r in found['runs'])
        assert client.get('/api/status?limit=101', headers=headers).status_code == 422
        assert client.get('/api/status?offset=-1', headers=headers).status_code == 422
        assert client.get('/api/status?limit=8').status_code == 401


def test_private_continuity_option_offline_restart_and_paid_gate(tmp_path):
    data = tmp_path / "data"
    with TestClient(create_app(data, tmp_path / "missing")) as client:
        headers = {"X-Control-Token": (data / "control_token").read_text()}
        assert 'value="private_continuity"' in client.get("/").text
        body = {"world_version": "shared-v1", "condition": "private_continuity", "mode": "fake", "decisions": 6}
        result = client.post("/api/runs", headers=headers, json=body)
        assert result.status_code == 202
        run_id = result.json()["run_id"]
        run = wait_for(client, headers, run_id)
        assert run["status"] == "completed"
        assert run["decisions"][0]["context"]["version"] == "shared-continuity-v1"
        assert run["decisions"][0]["context"]["private_record"] is None
        assert client.post("/api/runs", headers=headers, json={**body, "mode": "openrouter"}).status_code == 422
    with TestClient(create_app(data, tmp_path / "missing")) as client:
        headers = {"X-Control-Token": (data / "control_token").read_text()}
        assert client.get(f"/api/runs/{run_id}", headers=headers).json()["decisions"] == run["decisions"]


def test_assigned_memory_diagnostic_offline_roundtrip(tmp_path):
    with TestClient(create_app(tmp_path / "data", tmp_path / "missing")) as client:
        headers = {"X-Control-Token": (tmp_path / "data/control_token").read_text()}
        body = {"world_version": "shared-v1", "condition": "memory_diagnostic", "mode": "fake", "decisions": 4}
        assert client.post("/api/runs", headers=headers, json={**body, "decisions": 6}).status_code == 422
        submitted = client.post("/api/runs", headers=headers, json=body)
        assert submitted.status_code == 202
        run = wait_for(client, headers, submitted.json()["run_id"])
        assert run["status"] == "completed"
        assert run["decisions"][0]["result"]["status"] == "private_record_updated"
        assert run["decisions"][3]["result"]["text"] == "diagnostic-seed-cedar-17"
        assert run["summary"]["model_calls"] == 0


def test_clear_world_offline_condition_has_legible_context(tmp_path):
    with TestClient(create_app(tmp_path / "data", tmp_path / "missing")) as client:
        headers = {"X-Control-Token": (tmp_path / "data/control_token").read_text()}
        submitted = client.post("/api/runs", headers=headers, json={"world_version": "shared-v1",
            "condition": "clear_world", "mode": "fake", "decisions": 6})
        assert submitted.status_code == 202
        run = wait_for(client, headers, submitted.json()["run_id"])
        assert run["status"] == "completed"
        context = run["decisions"][0]["context"]
        assert context["version"] == "shared-clear-world-v1"
        assert "satiety" in context["observation"] and "inventory" in context["observation"]
        assert run["summary"]["model_calls"] == 0


def test_maintenance_lock_blocks_new_runs_and_observer_without_model_calls(tmp_path):
    import fcntl
    secret = tmp_path / 'key'
    secret.write_text('fixture-only')
    data = tmp_path / 'data'
    with TestClient(create_app(data, secret)) as client:
        headers = {'X-Control-Token': client.app.state.control.token}
        with (data / 'maintenance.lock').open('a+') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            response = client.post('/api/runs', headers=headers, json={'mode': 'fake', 'decisions': 6})
            assert response.status_code == 503
            assert client.get('/api/status', headers=headers).json()['runs'] == []
            with pytest.raises(Exception) as error:
                client.app.state.control.observe(None)
            assert error.value.status_code == 503
        assert client.get('/healthz').status_code == 200


def test_local_access_opens_without_token_and_requires_same_origin_for_actions(tmp_path):
    data = tmp_path / 'data'
    with TestClient(create_app(data, tmp_path / 'key', auth_mode='local'),
                    base_url='http://zimaos.local:8787') as client:
        assert 'data-access="local"' in client.get('/').text
        assert client.get('/api/status').status_code == 200
        assert client.post('/api/readiness').status_code == 403
        assert client.post('/api/readiness', headers={'Origin': 'http://other.example'}).status_code == 403
        # Same-origin reaches readiness validation (missing secret), rather than login.
        assert client.post('/api/readiness', headers={'Origin': 'http://zimaos.local:8787'}).status_code == 400
        paid = client.post('/api/runs', headers={'Origin': 'http://zimaos.local:8787'},
                           json={'mode': 'openrouter', 'authorize_paid': False})
        assert paid.status_code == 422
