import json
from copy import deepcopy
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from openai import APIStatusError
from openai import APITimeoutError

from terrarium.inference import InferenceLedger, Paused
from terrarium.persistence import Store
from terrarium.provider_loop import advance_provider_run, create_provider_run
from terrarium.providers.openrouter import OpenRouterProvider, PreflightError, client_for
from terrarium.runner import build_context
from terrarium.world import WorldState


MODEL = "example/model-v1"
CATALOG = {"data": {"id": MODEL, "endpoints": [{
    "tag": "example/fp16", "provider_name": "Example", "model_id": MODEL,
    "status": 0, "context_length": 4096, "max_completion_tokens": 1024,
    "supported_parameters": ["max_tokens", "reasoning", "response_format", "tools", "tool_choice"],
    "pricing": {"prompt": "0.000001", "completion": "0.000002", "request": "0", "image": "0"},
}]}}


def completion(content='{"action":{"kind":"move","destination":"room_b"}}'):
    return {"id": "gen-fixture", "object": "chat.completion", "created": 0,
            "model": MODEL, "provider": "Example",
            "choices": [{"index": 0, "finish_reason": "stop", "message": {
                "role": "assistant", "content": content}}],
            "usage": {"prompt_tokens": 20, "completion_tokens": 10, "total_tokens": 30,
                      "cost": 0.0000401},
            "openrouter_metadata": {"requested": MODEL, "strategy": "direct", "attempt": 1,
                "is_byok": False, "endpoints": {"available": [
                    {"provider": "Example", "model": MODEL, "selected": True}]}}}


def adapter(*, mode="structured", catalog=None, reply=None, status=200, pinned=None):
    calls = []
    def handler(request):
        calls.append(request)
        if request.method == "GET":
            assert request.url.path == f"/api/v1/models/{MODEL}/endpoints"
            return httpx.Response(200, json=catalog or CATALOG)
        return httpx.Response(status, json=reply if reply is not None else completion())
    client = client_for("fixture-key-not-real", httpx.Client(transport=httpx.MockTransport(handler)))
    provider = OpenRouterProvider.preflight(client, model=MODEL, endpoint="example/fp16", mode=mode,
        prompt_ceiling="0.000001", completion_ceiling="0.000002", pinned_manifest=pinned)
    return provider, calls


def run_one(tmp_path, provider):
    store = Store(tmp_path / "world.sqlite")
    create_provider_run(store, "demo", provider, "2026-12", monthly_cap=100000, run_cap=10000)
    return store


def test_structured_sdk_http_contract_and_common_world_loop(tmp_path):
    provider, calls = adapter()
    with run_one(tmp_path, provider) as store:
        records = advance_provider_run(store, "demo", provider, steps=1)
        record = records[0]
        assert record["state_after"] == {"location": "room_b"}
        assert record["inference_cost_microdollars"] == 41  # Conservatively rounded up.
        assert record["model_calls"] == 1
        assert record["provider_metadata"]["endpoint_verified"] is False
        request = json.loads(calls[-1].content)
        assert "tools" not in request
        assert request["response_format"]["json_schema"]["strict"] is True
        assert request["provider"]["only"] == ["example/fp16"]
        assert request["provider"]["allow_fallbacks"] is False
        assert request["provider"]["require_parameters"] is True
        assert request["provider"]["data_collection"] == "deny"
        assert request["provider"]["zdr"] is True
        assert request["provider"]["max_price"]["prompt"] == 1
        assert request["reasoning"] == {"enabled": False}
        assert calls[-1].headers["x-openrouter-metadata"] == "enabled"
        attempt = InferenceLedger(store).attempt("demo:1")
        assert attempt["reserve"] == 4352
        assert "fixture-key-not-real" not in attempt["request"]


def test_native_tools_mode_is_separate(tmp_path):
    response = completion(None)
    response["choices"][0]["finish_reason"] = "tool_calls"
    response["choices"][0]["message"]["tool_calls"] = [{"id": "call-1", "type": "function",
        "function": {"name": "move", "arguments": '{"destination":"room_b"}'}}]
    provider, calls = adapter(mode="tools", reply=response)
    with run_one(tmp_path, provider) as store:
        record = advance_provider_run(store, "demo", provider, steps=1)[0]
        assert record["result"]["status"] == "moved"
        assert record["provider_metadata"]["tool_call_id"] == "call-1"
        request = json.loads(calls[-1].content)
        assert "response_format" not in request
        assert {tool["function"]["name"] for tool in request["tools"]} == {"move", "wait"}


@pytest.mark.parametrize("content", ['broken json', '{"action":{"kind":"move"}}',
    '{"action":{"kind":"move","destination":"room_c"}}'])
def test_bad_model_output_is_billed_but_does_not_mutate_world(tmp_path, content):
    provider, _ = adapter(reply=completion(content))
    with run_one(tmp_path, provider) as store:
        record = advance_provider_run(store, "demo", provider, steps=1)[0]
        assert record["result"]["status"] in ("invalid_output", "rejected")
        assert record["state_after"] == record["state_before"]
        assert record["inference_cost_microdollars"] == 41
        assert record["provider_metadata"]["output"]["content"] == content


@pytest.mark.parametrize("failure", ["missing_cost", "missing_route", "wrong_model", "wrong_provider", "fallback", "transformation"])
def test_uncertain_billing_or_routing_pauses_without_world_effect(tmp_path, failure):
    response = completion()
    if failure == "missing_cost":
        del response["usage"]["cost"]
    elif failure == "missing_route":
        del response["openrouter_metadata"]
    elif failure == "wrong_model":
        response["model"] = "different/model"
    elif failure == "wrong_provider":
        response["provider"] = "Different"
    elif failure == "fallback":
        response["openrouter_metadata"]["attempt"] = 2
    else:
        response["openrouter_metadata"]["pipeline"] = [{"type": "context_compression"}]
    provider, calls = adapter(reply=response)
    with run_one(tmp_path, provider) as store:
        with pytest.raises((ValueError, Paused)):
            advance_provider_run(store, "demo", provider, steps=1)
        assert store.replay("demo") == []
        ledger = InferenceLedger(store)
        with pytest.raises(Paused):
            advance_provider_run(store, "demo", provider, steps=1)
        assert len([call for call in calls if call.method == "POST"]) == 1
        if failure != "missing_cost":
            assert ledger.attempt("demo:1")["actual"] == 41
        assert ledger.budget_status("demo")["run_budget"]["paused"]


def test_http_error_never_retries_or_advances_world(tmp_path):
    provider, calls = adapter(status=503, reply={"error": {"message": "fixture unavailable"}})
    with run_one(tmp_path, provider) as store:
        with pytest.raises(APIStatusError):
            advance_provider_run(store, "demo", provider, steps=1)
        assert len([call for call in calls if call.method == "POST"]) == 1
        assert store.replay("demo") == []
        assert InferenceLedger(store).attempt("demo:1")["status"] == "dispatched"


@pytest.mark.parametrize("failure", ["price", "fees", "support", "identity", "limits"])
def test_preflight_rejects_ineligible_endpoint_before_completion(failure):
    catalog = deepcopy(CATALOG)
    entry = catalog["data"]["endpoints"][0]
    if failure == "price":
        entry["pricing"]["prompt"] = "0.1"
    elif failure == "fees":
        entry["pricing"]["audio"] = "0.1"
    elif failure == "support":
        entry["supported_parameters"] = []
    elif failure == "identity":
        entry["model_id"] = "different/model"
    else:
        entry["max_completion_tokens"] = 10
    with pytest.raises(PreflightError):
        adapter(catalog=catalog)


def test_expired_card_fails_before_inference_and_requalification_preserves_manifest():
    provider, calls = adapter()
    saved = provider.manifest()
    provider._checked_at = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    with pytest.raises(PreflightError, match="expired"):
        provider.build_request(build_context(WorldState(), None), 1)
    assert len(calls) == 1
    requalified, _ = adapter(pinned=saved)
    assert requalified.manifest() == saved


@pytest.mark.parametrize("failure", ["refusal", "truncated", "multiple_tools", "tool_identity"])
def test_refused_truncated_or_ambiguous_actions_are_billed_invalid_output(tmp_path, failure):
    response = completion()
    mode = "structured"
    message = response["choices"][0]["message"]
    if failure == "refusal":
        message["refusal"] = "fixture refusal"
    elif failure == "truncated":
        response["choices"][0]["finish_reason"] = "length"
    else:
        mode = "tools"
        response["choices"][0]["finish_reason"] = "tool_calls"
        message["tool_calls"] = [{"id": "one", "type": "function",
            "function": {"name": "wait", "arguments": "{}"}}]
        if failure == "multiple_tools":
            message["tool_calls"].append({"id": "two", "type": "function",
                "function": {"name": "wait", "arguments": "{}"}})
        else:
            message["tool_calls"][0]["function"]["arguments"] = '{"kind":"move","destination":"room_b"}'
    provider, _ = adapter(mode=mode, reply=response)
    with run_one(tmp_path, provider) as store:
        record = advance_provider_run(store, "demo", provider, steps=1)[0]
        assert record["result"]["status"] == "invalid_output"
        assert record["inference_cost_microdollars"] == 41
        assert record["state_before"] == record["state_after"]


def test_sdk_timeout_is_not_retried(tmp_path):
    provider, _ = adapter()
    calls = []
    def timeout(request):
        calls.append(request)
        raise httpx.ReadTimeout("fixture timeout", request=request)
    provider.client = client_for("fixture-key-not-real", httpx.Client(transport=httpx.MockTransport(timeout)))
    with run_one(tmp_path, provider) as store:
        with pytest.raises(APITimeoutError):
            advance_provider_run(store, "demo", provider, steps=1)
        assert len(calls) == 1
        assert InferenceLedger(store).attempt("demo:1")["status"] == "dispatched"


def test_shared_runtime_does_not_import_fixtures():
    import os
    import subprocess
    import sys
    from pathlib import Path
    subprocess.run([sys.executable, "-c", "import sys; import terrarium.provider_loop; "
                    "import terrarium.providers.openrouter; assert 'terrarium.fixtures' not in sys.modules"],
                   env={**os.environ, "PYTHONPATH": str(Path("src").resolve())}, check=True, timeout=10)
