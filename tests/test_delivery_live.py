"""Actual SDK against mocked HTTP; no network or credentials."""
import json
from copy import deepcopy

import httpx
import pytest

from terrarium.delivery_diagnostic import RECIPIENTS
from terrarium.delivery_live import (
    AGGREGATE_CAP, DeliveryLiveProvider, run_batch,
)
from terrarium.inference import Paused
from terrarium.persistence import Store
from terrarium.providers.openrouter import OpenRouterProvider, client_for

MODEL = 'example/model-v1'


def adapter(*, mode='tools', fail=False, expensive=False, drift=False):
    calls = []
    catalog = {'data': {'id': MODEL, 'endpoints': [{
        'tag': 'example/fp16', 'provider_name': 'Example', 'model_id': MODEL,
        'status': 0, 'context_length': 4096, 'max_completion_tokens': 1024,
        'supported_parameters': ['max_tokens', 'temperature', 'tools', 'tool_choice',
                                 'response_format', 'structured_outputs'],
        'supports_tool_choice': {'required': True},
        'pricing': {'prompt': '0.00001' if expensive else '0.000001',
                    'completion': '0.000002', 'request': '0'},
    }]}}

    def handler(request):
        if request.method == 'GET':
            return httpx.Response(200, json=catalog)
        payload = json.loads(request.content)
        calls.append(payload)
        if fail:
            raise httpx.ReadTimeout('uncertain dispatch', request=request)
        context = json.loads(payload['messages'][1]['content'])
        feedback = context['previous_result'] or {}
        if feedback.get('status') == 'read':
            text = feedback['text']
            target = next((r for r in RECIPIENTS if text == f'Deliver parcel to {r}.'), None)
            action = {'kind': 'give', 'object_id': 'parcel', 'recipient': target} if target else {'kind': 'wait'}
        elif context['observation']['inventory']:
            action = {'kind': 'read_message', 'object_id': 'parcel'}
        else:
            action = {'kind': 'wait'}
        if mode == 'tools':
            args = deepcopy(action)
            name = args.pop('kind')
            message = {'role': 'assistant', 'content': None, 'tool_calls': [
                {'id': f'call-{len(calls)}', 'type': 'function',
                 'function': {'name': name, 'arguments': json.dumps(args)}}]}
        else:
            message = {'role': 'assistant', 'content': json.dumps({'action': action})}
        return httpx.Response(200, json={
            'id': f'gen-{len(calls)}', 'object': 'chat.completion', 'created': 0,
            'model': MODEL, 'provider': 'Example',
            'choices': [{'index': 0, 'finish_reason': 'tool_calls' if mode == 'tools' else 'stop',
                         'message': message}],
            'usage': {'prompt_tokens': 20, 'completion_tokens': 10, 'total_tokens': 30, 'cost': 0.00004},
            'openrouter_metadata': {'requested': MODEL, 'strategy': 'fallback' if drift else 'direct',
                'attempt': 1, 'is_byok': False, 'endpoints': {'available': [
                    {'provider': 'Example', 'model': MODEL, 'selected': True}]}},
        })

    client = client_for('fake-key', httpx.Client(transport=httpx.MockTransport(handler)))
    provider = OpenRouterProvider.preflight(client, model=MODEL, endpoint='example/fp16',
        mode=mode, prompt_ceiling='0.00001', completion_ceiling='0.000002',
        max_output_tokens=256, decision_limit=16, world_version='shared-v1', condition='delivery_diagnostic')
    return provider, calls


@pytest.mark.parametrize('mode', ['tools', 'structured'])
def test_batch_only_dispatches_24_courier_requests_and_preserves_evidence(tmp_path, mode):
    provider, calls = adapter(mode=mode)
    with Store(tmp_path / 'live.sqlite') as store:
        report = run_batch(store, provider, month='synthetic-mocked-month')
        assert report['model_calls'] == len(calls) == 24
        assert report['actual_microdollars'] == 24 * 40
        assert sum(t['score']['success'] for t in report['trials']) == 3
        assert report['limits']['per_trial_cap_microdollars'] * 6 <= AGGREGATE_CAP
        run = report['trials'][0]['run_id']
        records = store.replay(run)
        assert [r['decision_id'] for r in records if r['model_calls']] == [7, 10, 13, 16]
        assert all(r['provider_calls'] == r['model_calls'] for r in records)
        assert all(r['inference_cost_microdollars'] == 0 for r in records if not r['model_calls'])
        for request in calls:
            data = json.loads(request['messages'][1]['content'])
            assert data['observation']['agent_id'] == 'courier'
            assert request['temperature'] == 0
            assert not {'scripted_setup', 'evaluator_target', 'script', 'initial_state'} & request.keys()
        # First courier request for each trial does not expose message payload.
        assert all('Deliver parcel to' not in json.dumps(calls[i]) for i in range(0, 24, 4))
        # Control requests expose neither of the informative target strings.
        for index, trial in enumerate(report['trials']):
            if not trial['informative']:
                assert 'Deliver parcel to' not in json.dumps(calls[index * 4:index * 4 + 4])
        before = len(calls)
    with Store(tmp_path / 'live.sqlite', readonly=True) as store:
        assert store.replay(run) == records
    assert len(calls) == before


@pytest.mark.parametrize('kwargs,exception', [({'fail': True}, Exception), ({'drift': True}, Paused)])
def test_uncertain_or_changed_route_stops_whole_batch_without_retry(tmp_path, kwargs, exception):
    provider, calls = adapter(**kwargs)
    with Store(tmp_path / 'paused.sqlite') as store:
        with pytest.raises(exception):
            run_batch(store, provider)
        assert len(calls) == 1
        row = store.connection.execute("SELECT * FROM inference_attempts WHERE decision_id=7").fetchone()
        if kwargs.get('fail'):
            assert row['status'] == 'dispatched' and row['reserve'] > 0
        else:
            assert row['actual'] == 40 and row['pause_reason']
        with pytest.raises(ValueError, match='empty dedicated'):
            run_batch(store, provider)
        assert len(calls) == 1


def test_expensive_reservation_fails_before_any_dispatch_or_run_creation(tmp_path):
    provider, calls = adapter(expensive=True)
    with Store(tmp_path / 'expensive.sqlite') as store:
        with pytest.raises(ValueError, match='cannot fit'):
            run_batch(store, provider)
        assert not store.connection.execute('SELECT * FROM runs').fetchall()
    assert calls == []


def test_invalid_decisions_and_profile_rejected():
    provider, _ = adapter()
    wrapper = DeliveryLiveProvider(provider, RECIPIENTS[0], True)
    for decision in (0, 17, True):
        with pytest.raises(ValueError):
            wrapper.is_scripted_decision(decision)
    provider._profile['context_version'] = 'shared-clear-world-v1'
    with pytest.raises(ValueError, match='qualified'):
        DeliveryLiveProvider(provider, RECIPIENTS[0], True)


def test_cli_preview_prints_short_summary_and_never_posts(tmp_path, monkeypatch, capsys):
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location('delivery_cli', Path(__file__).parents[1] / 'scripts/run_delivery_diagnostic.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    provider, calls = adapter()
    monkeypatch.setattr(module, 'client_for', lambda key: provider.client)
    key_file = tmp_path / 'key'
    key_file.write_text('not-a-real-key')
    preview_file = tmp_path / 'preview.json'
    monkeypatch.setattr('sys.argv', ['diagnostic', '--api-key-file', str(key_file),
        '--model', MODEL, '--endpoint', 'example/fp16', '--prompt-ceiling', '0.000001',
        '--completion-ceiling', '0.000002', '--preview-file', str(preview_file)])
    assert module.main() == 0
    output = capsys.readouterr().out
    assert 'Preview only' in output and len(output.splitlines()) <= 6
    assert 'not-a-real-key' not in preview_file.read_text()
    assert calls == []
