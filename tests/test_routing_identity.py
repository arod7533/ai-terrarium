"""Real routing fields with clearly synthetic body/usage for offline recovery tests."""
import json
from copy import deepcopy
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from terrarium.dashboard import RunSpec, create_app
from terrarium.decisions import build_context
from terrarium.inference import InferenceLedger, Paused
from terrarium.persistence import Store
from terrarium.provider_loop import advance_provider_run
from terrarium.providers.base import ProviderResult, ReceivedResponse
from terrarium.providers.openrouter import OpenRouterProvider, PreflightError, client_for
from terrarium.world import WorldState


FIXTURES = Path(__file__).parent / "fixtures"
CATALOG = json.loads((FIXTURES / "openrouter_catalog_mistral.json").read_text())
LIVE_ROUTE = json.loads((FIXTURES / "mistral_native_routing.json").read_text())
MODEL = LIVE_ROUTE["model"]
NATIVE = LIVE_ROUTE["routing"]["endpoints"]["available"][0]["model"]
PAUSE = "Missing or unexpected routing evidence, fallback or request transformation"


def make_client(key="fixture-key", catalog=None):
    def handler(request):
        assert request.method == "GET", "Saved-response recheck must never dispatch inference"
        return httpx.Response(200, json=catalog or CATALOG)
    return client_for(key, httpx.Client(transport=httpx.MockTransport(handler)))


def preflight(client=None, pinned=None, upgrade=False):
    return OpenRouterProvider.preflight(client or make_client(), model=MODEL, endpoint="deepinfra/fp8",
        mode="structured", prompt_ceiling="0.000000075", completion_ceiling="0.0000002",
        decision_limit=3, pinned_manifest=pinned, allow_identity_upgrade=upgrade)


def evidence():
    return {"model": MODEL, "provider": "DeepInfra", "id": "fixture-receipt",
        "http_status": 200, "openrouter_metadata": deepcopy(LIVE_ROUTE["routing"]),
        "usage": {"prompt_tokens": 100, "completion_tokens": 4, "total_tokens": 104, "cost": 0.000009},
        "choices": [{"finish_reason": "stop", "message": {"content": '{"action":{"kind":"wait"}}'}}]}


def legacy_profile(provider):
    profile = provider.manifest()
    profile["adapter_version"] = "openrouter-v2"
    del profile["routing_model_ids"]
    del profile["routing_identity_source"]
    return profile


def seed_legacy_pause(store):
    provider = preflight()
    ledger = InferenceLedger(store)
    ledger.configure("legacy", "2026-12", 20_000_000, 100_000, run_manifest=legacy_profile(provider))
    ledger.prepare("legacy:1", "legacy", 1, provider.build_request(build_context(WorldState(), None), 1), 9626)
    class OldParser:
        def __call__(self, request):
            return ReceivedResponse(evidence())
        def normalize_response(self, received):
            return ProviderResult({"kind": "wait"}, 9, received["usage"], "fixture-receipt", {"pause_reason": PAUSE})
    with pytest.raises(Paused):
        ledger.execute("legacy:1", OldParser())
    return ledger


def test_captured_native_id_is_accepted_only_with_reviewed_catalog_identity():
    provider = preflight()
    result = provider.normalize_response(evidence())
    assert "pause_reason" not in result.metadata
    assert result.cost_microdollars == 9
    assert result.metadata["selected_model"] == NATIVE
    assert result.metadata["endpoint_verified"] is False
    assert result.metadata["routing_model_ids"] == [MODEL, NATIVE]
    catalog = deepcopy(CATALOG)
    catalog["data"]["endpoints"][0]["name"] = "DeepInfra | an-unreviewed-revision"
    with pytest.raises(PreflightError, match="identity"):
        preflight(make_client(catalog=catalog))


@pytest.mark.parametrize("failure", ["other_revision", "other_provider", "fallback", "transformation", "root_alias"])
def test_identity_fix_does_not_allow_fallback_or_arbitrary_aliases(failure):
    response = evidence()
    routing = response["openrouter_metadata"]
    selected = routing["endpoints"]["available"][0]
    if failure == "other_revision":
        selected["model"] = MODEL + "-9999"
    elif failure == "other_provider":
        selected["provider"] = "Different"
    elif failure == "fallback":
        routing["attempt"] = 2
    elif failure == "transformation":
        routing["pipeline"] = [{"type": "context_compression"}]
    else:
        response["model"] = NATIVE  # Root model must still identify the canonical request.
    assert preflight().normalize_response(response).metadata.get("pause_reason")


def test_recheck_preserves_charge_receipt_and_request_without_world_effect(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        ledger = seed_legacy_pause(store)
        before = ledger.attempt("legacy:1")
        previous = json.loads(store._run("legacy")["manifest"])
        with pytest.raises(PreflightError):
            preflight(pinned=previous)  # Ordinary resume cannot silently upgrade the profile.
        provider = preflight(pinned=previous, upgrade=True)
        ledger.revalidate_routing("legacy:1", provider)
        after = ledger.attempt("legacy:1")
        for field in ("actual", "reserve", "request", "received_evidence", "latency_ms", "status"):
            assert after[field] == before[field]
        assert after["pause_reason"] is None
        assert ledger.budget_status("legacy")["run_budget"]["actual"] == 9
        assert store.replay("legacy") == []
        assert json.loads(store._run("legacy")["manifest"])["adapter_version"] == "openrouter-v3"
        assert store.connection.execute("SELECT COUNT(*) FROM inference_audit WHERE event='routing_revalidated'").fetchone()[0] == 1
        # This callback rejects POST; recovery of this already billed response must not call it.
        response = ledger.execute("legacy:1", provider)
        assert response["provider_request_id"] == "fixture-receipt"
        records = advance_provider_run(store, "legacy", provider, steps=1)
        assert len(records) == 1
        assert records[0]["result"]["status"] == "waited"
        assert ledger.budget_status("legacy")["run_budget"]["actual"] == 9


def test_failed_recheck_cannot_change_price_or_billing(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        ledger = seed_legacy_pause(store)
        before = ledger.attempt("legacy:1")
        previous = json.loads(store._run("legacy")["manifest"])
        provider = preflight(pinned=previous, upgrade=True)
        provider._profile["prices_usd"]["prompt"] = "0"
        with pytest.raises(ValueError, match="settings"):
            ledger.revalidate_routing("legacy:1", provider)
        assert ledger.attempt("legacy:1") == before
        provider = preflight(pinned=previous, upgrade=True)
        normalize = provider.normalize_response
        provider.normalize_response = lambda received: ProviderResult(
            {"kind": "wait"}, 0, received["usage"], "fixture-receipt", normalize(received).metadata)
        with pytest.raises(ValueError, match="billing"):
            ledger.revalidate_routing("legacy:1", provider)
        assert ledger.attempt("legacy:1") == before


def test_authenticated_ui_recheck_uses_catalog_get_and_no_inference(tmp_path, monkeypatch):
    monkeypatch.setattr("terrarium.dashboard.client_for", make_client)
    secret = tmp_path / "key"
    secret.write_text("fixture-key")
    app = create_app(tmp_path / "data", secret)
    with TestClient(app) as client:
        with Store(app.state.control.database) as store:
            seed_legacy_pause(store)
            spec = RunSpec(mode="openrouter", decisions=3, model=MODEL, endpoint="deepinfra/fp8", authorize_paid=True,
                           prompt_ceiling_per_million=0.075, completion_ceiling_per_million=0.2)
            store.connection.execute("INSERT INTO app_runs(run_id,spec,status,message) VALUES ('legacy',?,'paused',?)", (spec.model_dump_json(), PAUSE))
        headers = {"X-Control-Token": app.state.control.token}
        assert client.post("/api/runs/legacy/revalidate").status_code == 401
        before = client.get("/api/runs/legacy", headers=headers).json()
        assert before["can_revalidate"]
        assert before["attempts"][0]["routing_evidence"]["endpoints"]["available"][0]["model"] == NATIVE
        assert client.post("/api/runs/legacy/revalidate", headers=headers).status_code == 200
        after = client.get("/api/runs/legacy", headers=headers).json()
        assert after["status"] == "paused"
        assert not after["can_revalidate"]
        assert after["summary"]["inference_cost_microdollars"] == 9
        assert after["decisions"] == []


def test_recheck_transaction_rolls_back_validation_and_profile_together(tmp_path, monkeypatch):
    with Store(tmp_path / "world.sqlite") as store:
        ledger = seed_legacy_pause(store)
        before = ledger.attempt("legacy:1")
        previous = json.loads(store._run("legacy")["manifest"])
        provider = preflight(pinned=previous, upgrade=True)
        def audit_failure(*args):
            raise RuntimeError("injected audit failure")
        monkeypatch.setattr(ledger, "_event", audit_failure)
        with pytest.raises(RuntimeError, match="audit"):
            ledger.revalidate_routing("legacy:1", provider)
        assert ledger.attempt("legacy:1") == before
        assert json.loads(store._run("legacy")["manifest"]) == previous


def test_recheck_cannot_clear_unknown_billing_or_accept_another_revision(tmp_path):
    with Store(tmp_path / "world.sqlite") as store:
        ledger = seed_legacy_pause(store)
        previous = json.loads(store._run("legacy")["manifest"])
        provider = preflight(pinned=previous, upgrade=True)
        received = evidence()
        received["openrouter_metadata"]["endpoints"]["available"][0]["model"] = MODEL + "-9999"
        store.connection.execute("UPDATE inference_attempts SET received_evidence=? WHERE attempt_id='legacy:1'", (json.dumps(received),))
        before = ledger.attempt("legacy:1")
        with pytest.raises(Paused):
            ledger.revalidate_routing("legacy:1", provider)
        assert ledger.attempt("legacy:1") == before
        store.connection.execute("UPDATE inference_attempts SET status='dispatched',actual=NULL WHERE attempt_id='legacy:1'")
        with pytest.raises(ValueError, match="settled"):
            ledger.revalidate_routing("legacy:1", provider)
