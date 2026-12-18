import json
from copy import deepcopy
from datetime import datetime, timedelta, timezone

import httpx
import pytest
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
    "supported_parameters": ["max_tokens", "reasoning", "response_format", "structured_outputs", "tools", "tool_choice"],
    "supports_tool_choice": {"auto": True, "required": True},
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
        assert request["tool_choice"] == "required"
        assert "Call exactly one provided tool" in request["messages"][0]["content"]
        assert "parallel_tool_calls" not in request
        assert "response_format" not in request
        assert {tool["function"]["name"] for tool in request["tools"]} == {"move", "wait"}


@pytest.mark.parametrize("content,expected", [('broken json', 'invalid_output'),
    ('{"action":{"kind":"move"}}', 'invalid_output'),
    ('{"action":{"kind":"move","destination":"room_c"}}', 'rejected')])
def test_bad_model_output_is_billed_but_does_not_mutate_world(tmp_path, content, expected):
    provider, _ = adapter(reply=completion(content))
    with run_one(tmp_path, provider) as store:
        record = advance_provider_run(store, "demo", provider, steps=1)[0]
        assert record["result"]["status"] == expected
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
        with pytest.raises(Paused):
            advance_provider_run(store, "demo", provider, steps=1)
        assert store.replay("demo") == []
        ledger = InferenceLedger(store)
        with pytest.raises(Paused):
            advance_provider_run(store, "demo", provider, steps=1)
        assert len([call for call in calls if call.method == "POST"]) == 1
        attempt = ledger.attempt("demo:1")
        assert json.loads(attempt["received_evidence"])["id"] == "gen-fixture"
        assert json.loads(attempt["response"])["provider_request_id"] == "gen-fixture"
        if failure != "missing_cost":
            assert attempt["actual"] == 41
        else:
            assert attempt["actual"] is None
            assert attempt["status"] == "dispatched"
            assert ledger.budget_status("demo")["run_budget"]["reserved"] == 4352
        assert ledger.budget_status("demo")["run_budget"]["paused"]


def test_http_error_never_retries_or_advances_world(tmp_path):
    provider, calls = adapter(status=503, reply={"error": {"message": "fixture unavailable"}})
    with run_one(tmp_path, provider) as store:
        with pytest.raises(Paused):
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


@pytest.mark.parametrize("failure", ["missing_id", "empty_id", "wrong_type", "missing_function"])
def test_incomplete_tool_envelope_never_publishes_partial_proposal(tmp_path, failure):
    response = completion(None)
    response["choices"][0]["finish_reason"] = "tool_calls"
    call = {"id": "call-1", "type": "function", "function": {
        "name": "move", "arguments": '{"destination":"room_b"}'}}
    if failure == "missing_id":
        del call["id"]
    elif failure == "empty_id":
        call["id"] = ""
    elif failure == "wrong_type":
        call["type"] = "unknown"
    else:
        del call["function"]
    response["choices"][0]["message"]["tool_calls"] = [call]
    provider, _ = adapter(mode="tools", reply=response)
    with run_one(tmp_path, provider) as store:
        record = advance_provider_run(store, "demo", provider, steps=1)[0]
        assert record["result"]["status"] == "invalid_output"
        assert record["state_after"] == {"location": "room_a"}
        assert record["inference_cost_microdollars"] == 41


@pytest.mark.parametrize("failure", ["null_endpoints", "null_available", "bad_usage", "bad_cost"])
def test_malformed_evidence_is_retained_without_losing_known_cost(tmp_path, failure):
    response = completion()
    if failure == "null_endpoints":
        response["openrouter_metadata"]["endpoints"] = None
    elif failure == "null_available":
        response["openrouter_metadata"]["endpoints"]["available"] = None
    elif failure == "bad_usage":
        del response["usage"]["total_tokens"]
    else:
        response["usage"]["cost"] = -1
    provider, calls = adapter(reply=response)
    with run_one(tmp_path, provider) as store:
        with pytest.raises(Paused):
            advance_provider_run(store, "demo", provider, steps=1)
        attempt = InferenceLedger(store).attempt("demo:1")
        received = json.loads(attempt["received_evidence"])
        assert received["id"] == "gen-fixture"
        assert received["choices"][0]["message"]["content"] == response["choices"][0]["message"]["content"]
        assert attempt["actual"] == (None if failure == "bad_cost" else 41)
        assert store.replay("demo") == []
        with pytest.raises(Paused):
            advance_provider_run(store, "demo", provider, steps=1)
        assert len([call for call in calls if call.method == "POST"]) == 1


def test_nonreasoning_endpoint_and_omitted_request_fee_are_supported():
    catalog = deepcopy(CATALOG)
    entry = catalog["data"]["endpoints"][0]
    entry["supported_parameters"].remove("reasoning")
    del entry["pricing"]["request"]
    provider, _ = adapter(catalog=catalog)
    request = provider.build_request(build_context(WorldState(), None), 1)
    assert "reasoning" not in request
    assert request["provider"]["max_price"]["request"] == 0
    assert provider.reservation(request) == 4352


def test_recorded_public_catalog_contract_without_invented_fee_or_reasoning():
    from pathlib import Path
    catalog = json.loads((Path(__file__).parent / "fixtures/openrouter_catalog_mistral.json").read_text())
    calls = []
    def handler(request):
        calls.append(request)
        assert request.method == "GET"
        return httpx.Response(200, json=catalog)
    client = client_for("fixture-key-not-real", httpx.Client(transport=httpx.MockTransport(handler)))
    provider = OpenRouterProvider.preflight(client,
        model="mistralai/mistral-small-3.2-24b-instruct", endpoint="deepinfra/fp8", mode="structured",
        prompt_ceiling="0.000000075", completion_ceiling="0.0000002")
    request = provider.build_request(build_context(WorldState(), None), 1)
    assert "reasoning" not in request
    assert request["provider"]["only"] == ["deepinfra/fp8"]
    assert provider.reservation(request) == 9626
    assert len(calls) == 1  # Catalog-only transport, no paid request.


@pytest.mark.parametrize("field,value", [("prompt", None), ("completion", "unknown"), ("request", None)])
def test_unknown_or_null_price_is_an_actionable_preflight_failure(field, value):
    catalog = deepcopy(CATALOG)
    catalog["data"]["endpoints"][0]["pricing"][field] = value
    with pytest.raises(PreflightError, match="pricing"):
        adapter(catalog=catalog)


def test_pause_summary_includes_billed_attempt_without_world_decision(tmp_path):
    from terrarium.runner import summarize
    response = completion()
    response["provider"] = "Different"
    provider, _ = adapter(reply=response)
    with run_one(tmp_path, provider) as store:
        with pytest.raises(Paused):
            advance_provider_run(store, "demo", provider, steps=1)
    with Store(tmp_path / "world.sqlite", readonly=True) as store:
        summary = summarize(store.replay("demo"), provider.manifest(), store.inference_summary("demo"))
        assert summary["decisions"] == 0
        assert summary["inference_cost_microdollars"] == 41
        assert summary["committed_decision_cost_microdollars"] == 0
        assert summary["dispatched_attempts"] == 1
        assert summary["cost_scope"] == "run_attempts"
        assert summary["paused"] is True


@pytest.mark.parametrize("boundary", ["after_receipt", "after_provider_response"])
def test_crash_after_receipt_recovers_without_another_http_post(tmp_path, boundary):
    import os
    import subprocess
    import sys
    from pathlib import Path
    provider, _ = adapter()
    path = tmp_path / "world.sqlite"
    with run_one(tmp_path, provider):
        pass
    code = """
import json, os, runpy, sys
from terrarium.persistence import Store
from terrarium.provider_loop import advance_provider_run
ns = runpy.run_path('tests/test_openrouter.py')
def crash(boundary):
    if boundary == sys.argv[2]:
        os._exit(74)
with Store(sys.argv[1]) as store:
    provider, _ = ns['adapter'](pinned=json.loads(store._run('demo')['manifest']))
    advance_provider_run(store, 'demo', provider, steps=1, fault=crash)
"""
    result = subprocess.run([sys.executable, "-c", code, str(path), boundary],
        env={**os.environ, "PYTHONPATH": str(Path("src").resolve())}, capture_output=True, text=True, timeout=10)
    assert result.returncode == 74, result.stderr
    recovered, calls = adapter(pinned=provider.manifest())
    with Store(path) as store:
        assert store.replay("demo") == []
        assert InferenceLedger(store).attempt("demo:1")["received_evidence"] is not None
        record = advance_provider_run(store, "demo", recovered, steps=1)[0]
        assert record["result"]["status"] == "moved"
        assert record["inference_cost_microdollars"] == 41
        assert not [call for call in calls if call.method == "POST"]


def test_http_error_preserves_generation_header_and_excludes_hidden_fields(tmp_path):
    provider, _ = adapter()
    calls = []
    def handler(request):
        calls.append(request)
        return httpx.Response(503, headers={"x-generation-id": "gen-error-receipt"}, json={
            "error": {"message": "private diagnostic not allowlisted"},
            "usage": {"cost": 0.0000401, "prompt_tokens": 20, "completion_tokens": 10, "total_tokens": 30},
            "choices": [{"finish_reason": "stop", "message": {"content": "visible content",
                "reasoning": "hidden reasoning must not persist"}}]})
    provider.client = client_for("fixture-key-not-real", httpx.Client(transport=httpx.MockTransport(handler)))
    with run_one(tmp_path, provider) as store:
        with pytest.raises(Paused):
            advance_provider_run(store, "demo", provider, steps=1)
        attempt = InferenceLedger(store).attempt("demo:1")
        assert attempt["actual"] == 41
        assert json.loads(attempt["received_evidence"])["id"] == "gen-error-receipt"
        assert "hidden reasoning must not persist" not in attempt["received_evidence"]
        assert "private diagnostic not allowlisted" not in attempt["received_evidence"]
        assert "fixture-key-not-real" not in attempt["received_evidence"]
        assert store.replay("demo") == []
        assert len(calls) == 1


def test_nested_response_evidence_excludes_unknown_tool_and_usage_fields(tmp_path):
    response = completion(None)
    response["choices"][0]["finish_reason"] = "tool_calls"
    response["choices"][0]["message"]["tool_calls"] = [{"id": "call-1", "type": "function",
        "reasoning": "hidden call annotation", "function": {"name": "wait", "arguments": "{}",
            "reasoning": "hidden function annotation"}}]
    response["usage"]["completion_tokens_details"] = {"reasoning_tokens": 4, "reasoning": "hidden token annotation"}
    provider, _ = adapter(mode="tools", reply=response)
    with run_one(tmp_path, provider) as store:
        record = advance_provider_run(store, "demo", provider, steps=1)[0]
        received = InferenceLedger(store).attempt("demo:1")["received_evidence"]
        assert "hidden call annotation" not in received
        assert "hidden function annotation" not in received
        assert "hidden token annotation" not in received
        assert record["usage"]["completion_tokens_details"]["reasoning_tokens"] == 4
        assert record["result"]["status"] == "waited"


@pytest.mark.parametrize("support", [None, {}, {"auto": True}, {"required": False}])
def test_native_tools_require_explicit_required_support(support):
    catalog = deepcopy(CATALOG)
    catalog["data"]["endpoints"][0]["supports_tool_choice"] = support
    with pytest.raises(PreflightError, match="required support"):
        adapter(mode="tools", catalog=catalog)


def test_native_wait_and_plain_text_are_distinct_billed_outcomes(tmp_path):
    response = completion(None)
    response["choices"][0]["finish_reason"] = "tool_calls"
    response["choices"][0]["message"]["tool_calls"] = [{"id": "wait-1", "type": "function",
        "function": {"name": "wait", "arguments": "{}"}}]
    provider, calls = adapter(mode="tools", reply=response)
    with run_one(tmp_path, provider) as store:
        first = advance_provider_run(store, "demo", provider, steps=1)[0]
        assert first["result"]["status"] == "waited"
        response["choices"][0] = completion('```json\n{\n  "action": "wait"\n}\n```')["choices"][0]
        second = advance_provider_run(store, "demo", provider, steps=1)[-1]
        assert second["result"]["status"] == "invalid_output"
        assert second["proposal"] is None
        assert first["state_before"] == first["state_after"] == second["state_after"]
        assert [r["inference_cost_microdollars"] for r in store.replay("demo")] == [41, 41]
        assert len([c for c in calls if c.method == "POST"]) == 2


def test_parallel_tools_disabled_only_when_advertised_and_old_profile_rejected():
    catalog = deepcopy(CATALOG)
    catalog["data"]["endpoints"][0]["supported_parameters"].append("parallel_tool_calls")
    provider, _ = adapter(mode="tools", catalog=catalog)
    assert provider.build_request(build_context(WorldState(), None), 1)["parallel_tool_calls"] is False
    old = provider.manifest()
    old["adapter_version"] = "openrouter-v3"
    old.pop("tool_choice")
    old.pop("parallel_tool_control")
    with pytest.raises(PreflightError, match="saved profile"):
        adapter(mode="tools", catalog=catalog, pinned=old)


@pytest.mark.parametrize("mode", ["tools", "structured"])
def test_private_continuity_hosted_contract_restart_and_isolation(tmp_path, mode):
    from terrarium.private_continuity import ContinuityWorld
    requests = []

    def handler(request):
        if request.method == "GET":
            return httpx.Response(200, json=CATALOG)
        payload = json.loads(request.content)
        requests.append(payload)
        reply = completion(json.dumps({"action": {"kind": "update_private_record", "text": "Watch the stone"}}))
        if mode == "tools":
            reply["choices"][0].update(finish_reason="tool_calls", message={"role": "assistant", "content": None,
                "tool_calls": [{"id": "private-update", "type": "function", "function": {
                    "name": "update_private_record", "arguments": json.dumps({"text": "Watch the stone"})}}]})
        return httpx.Response(200, json=reply)

    client = client_for("fixture-key-not-real", httpx.Client(transport=httpx.MockTransport(handler)))
    kwargs = dict(model=MODEL, endpoint="example/fp16", mode=mode,
                  prompt_ceiling="0.000001", completion_ceiling="0.000002",
                  world_version="shared-v1", condition="private_continuity")
    provider = OpenRouterProvider.preflight(client, **kwargs)
    profile = provider.manifest()
    assert profile["context_version"] == "shared-continuity-v1"
    assert profile["initial_state"]["private_records"] == []
    path = tmp_path / "private.sqlite"
    with Store(path) as store:
        create_provider_run(store, "private", provider, "2026-12", 100000, 50000)
        advance_provider_run(store, "private", provider, steps=1)
    resumed = OpenRouterProvider.preflight(client, pinned_manifest=profile, **kwargs)
    with Store(path) as store:
        advance_provider_run(store, "private", resumed, steps=3)
        records = store.replay("private")
        assert all(r["result"]["status"] == "private_record_updated" for r in records)
        state = store.snapshot("private")["state"]
        assert isinstance(state, ContinuityWorld)
        assert len(state.private_records) == 3
    data = [json.loads(r["messages"][1]["content"]) for r in requests]
    assert [d["private_record"] for d in data[:3]] == [None] * 3
    assert data[3]["private_record"] == {"revision": 1, "text": "Watch the stone"}
    assert provider.reservation(requests[0]) == 4352  # Full context bound includes private text.
    if mode == "tools":
        tool = next(t["function"] for t in requests[0]["tools"]
                    if t["function"]["name"] == "update_private_record")
        assert set(tool["parameters"]["properties"]) == {"text"}
        assert tool["parameters"]["properties"]["text"]["maxLength"] == 2000
    else:
        actions = requests[0]["response_format"]["json_schema"]["schema"]["properties"]["action"]["anyOf"]
        assert any(a["properties"]["kind"]["enum"] == ["update_private_record"] for a in actions)
