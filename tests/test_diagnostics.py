import json
from pathlib import Path

import httpx
import pytest

from terrarium.diagnostics import diagnose
from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.providers.openrouter import OpenRouterProvider, PreflightError, client_for


def test_observed_wait_echo_stays_billed_invalid_and_real_wait_succeeds(tmp_path):
    from test_openrouter import CATALOG, MODEL, completion
    sample = json.loads(Path('tests/fixtures/shared_wait_echo.json').read_text())
    reply = completion(None)
    reply['usage'] = sample['usage']
    reply['choices'][0].update(finish_reason=sample['finish_reason'], message=sample['output'])
    requests = []
    def handler(request):
        if request.method == 'GET':
            return httpx.Response(200, json=CATALOG)
        requests.append(json.loads(request.content))
        return httpx.Response(200, json=reply)
    client = client_for('fixture-only', httpx.Client(transport=httpx.MockTransport(handler)))
    kwargs = dict(model=MODEL, endpoint='example/fp16', mode='tools',
                  prompt_ceiling='.000001', completion_ceiling='.000002',
                  world_version='shared-v1', max_output_tokens=256)
    provider = OpenRouterProvider.preflight(client, **kwargs)
    with Store(tmp_path / 'world.sqlite') as store:
        create_provider_run(store, 'demo', provider, '2026-12', 100000, 10000)
        first = advance_provider_run(store, 'demo', provider, steps=1)[-1]
        assert first['result']['status'] == 'invalid_output'
        assert first['proposal'] is None
        assert first['state_before']['objects'] == first['state_after']['objects']
        assert first['state_before']['residents'] == first['state_after']['residents']
        assert first['inference_cost_microdollars'] == 135
        diagnostics = diagnose([first], 256)
        assert diagnostics['findings'] == {'malformed_tool_arguments_json': 1, 'reported_output_at_limit': 1}
        assert 'wait tool takes no parameters' in requests[0]['messages'][0]['content']
        wait_schema = next(t['function'] for t in requests[0]['tools'] if t['function']['name'] == 'wait')
        assert wait_schema['parameters']['properties'] == {}
        assert wait_schema['parameters']['additionalProperties'] is False
        assert 'exactly {}' in wait_schema['description']
        reply['choices'][0]['message'] = {'tool_calls': [{'id': 'valid-wait', 'type': 'function',
            'function': {'name': 'wait', 'arguments': '{}'}}]}
        reply['usage'] = {'prompt_tokens': 20, 'completion_tokens': 3, 'total_tokens': 23, 'cost': .00001}
        second = advance_provider_run(store, 'demo', provider, steps=1)[-1]
        assert second['result']['status'] == 'waited'
        assert second['agent_id'] == 'agent_2'
        assert store.inference_summary('demo')['actual'] == 145
        # New request policy must never silently replace an older run's policy.
        old = provider.manifest()
        old['adapter_version'] = 'openrouter-shared-v1-tools'
        with pytest.raises(PreflightError, match='saved profile'):
            OpenRouterProvider.preflight(client, **kwargs, pinned_manifest=old)


def test_limit_flag_alone_does_not_reclassify_valid_action():
    record = {'decision_id': 1, 'agent_id': 'a', 'result': {'status': 'waited'},
              'usage': {'completion_tokens': 256}}
    assert diagnose([record], 256)['decisions'][0]['status'] == 'waited'
    assert diagnose([record], 256)['findings'] == {'reported_output_at_limit': 1}
    assert diagnose([], 256)['findings'] == {}


@pytest.mark.parametrize("calls", [[None], [{"function": ["malformed"]}], "malformed"])
def test_malformed_envelopes_are_inspectable(calls):
    record = {"decision_id": 1, "agent_id": "a", "result": {"status": "invalid_output"},
              "provider_metadata": {"output": {"tool_calls": calls}}, "usage": None}
    assert diagnose([record], 256)["findings"]["malformed_tool_envelope"] == 1


def test_saved_malformed_native_call_does_not_break_private_inspection(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from terrarium.dashboard import create_app
    from test_dashboard import wait_for
    from test_openrouter import CATALOG, MODEL, completion
    reply = completion(None)
    reply['choices'][0]['finish_reason'] = 'tool_calls'
    reply['choices'][0]['message']['tool_calls'] = [None]
    def handler(request):
        return httpx.Response(200, json=CATALOG if request.method == 'GET' else reply)
    monkeypatch.setattr('terrarium.dashboard.client_for', lambda key: client_for(
        key, httpx.Client(transport=httpx.MockTransport(handler))))
    secret = tmp_path / 'key'
    secret.write_text('fixture-only')
    app = create_app(tmp_path / 'data', secret)
    with TestClient(app) as client:
        headers = {'X-Control-Token': app.state.control.token}
        submitted = client.post('/api/runs', headers=headers, json={
            'mode': 'openrouter', 'world_version': 'shared-v1', 'model': MODEL,
            'endpoint': 'example/fp16', 'response_mode': 'tools', 'decisions': 1, 'authorize_paid': True})
        assert submitted.status_code == 202
        run = wait_for(client, headers, submitted.json()['run_id'])
        assert run['status'] == 'completed'
        assert run['decisions'][0]['result']['status'] == 'invalid_output'
        assert run['summary']['inference_cost_microdollars'] == 41
        assert run['diagnostics']['findings']['malformed_tool_envelope'] == 1
