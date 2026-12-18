import httpx
import pytest

from terrarium.conditions import BalancedRules, ExplorationRules
from terrarium.fixtures import SharedFixtureProvider
from terrarium.persistence import Store
from terrarium.provider_loop import advance_provider_run, create_provider_run
from terrarium.providers.openrouter import OpenRouterProvider, PreflightError, client_for
from terrarium.shared_world import initial_world, build_context


def adapter(condition, pinned=None):
    from test_openrouter import CATALOG, MODEL
    client = client_for('fixture-only', httpx.Client(transport=httpx.MockTransport(
        lambda request: httpx.Response(200, json=CATALOG))))
    return OpenRouterProvider.preflight(client, model=MODEL, endpoint='example/fp16', mode='tools',
        prompt_ceiling='.000001', completion_ceiling='.000002', world_version='shared-v1',
        condition=condition, pinned_manifest=pinned)


def test_condition_changes_motivation_not_world_or_action_contract():
    state = initial_world()
    baseline = BalancedRules.build_context(state)
    explore = ExplorationRules.build_context(state)
    assert 'Explore your surroundings' in explore['instructions']
    assert 'No goal, reward' in baseline['instructions']
    assert {k:v for k,v in baseline.items() if k not in ('version','instructions')} == {
        k:v for k,v in explore.items() if k not in ('version','instructions')}
    requests = [adapter(c).build_request(context, 1) for c,context in (
        ('baseline_balanced', baseline), ('exploration', explore))]
    assert requests[0]['tools'] == requests[1]['tools']
    assert requests[0]['messages'][1] == requests[1]['messages'][1]
    assert requests[0]['messages'][0]['content'].split(' Call exactly')[1] == requests[1]['messages'][0]['content'].split(' Call exactly')[1]
    assert 'wait tool takes' not in requests[1]['messages'][0]['content']
    assert 'exactly {}' not in str(requests[1]['tools'])
    proposal = {'kind':'move','destination':'room_b'}
    a = BalancedRules.resolve_decision('r',1,state,None,proposal)
    b = ExplorationRules.resolve_decision('r',1,state,None,proposal)
    assert a['state_after'] == b['state_after']
    assert a['result'] == b['result']
    # Original baseline remains its original treatment, not silently rewritten.
    assert build_context(state)['instructions'].endswith('Waiting is valid.')


def test_condition_is_pinned_and_cannot_change_on_resume():
    original = adapter('baseline').manifest()
    with pytest.raises(PreflightError, match='saved profile'):
        adapter('exploration', pinned=original)
    exploration = adapter('exploration').manifest()
    assert exploration['context_version'] == 'shared-explore-v1'
    assert adapter('exploration', pinned=exploration).manifest() == exploration
    with pytest.raises(PreflightError, match='saved profile'):
        adapter('baseline_balanced', pinned=exploration)


def test_exploration_context_survives_durable_resume_without_changing_fixture_actions(tmp_path):
    from terrarium.conditions import VERSIONS
    provider = SharedFixtureProvider()
    provider.profile.update(condition='exploration', context_version=VERSIONS['exploration'])
    path = tmp_path/'world.sqlite'
    with Store(path) as store:
        create_provider_run(store,'explore',provider,'2026-12',10000,5000)
        advance_provider_run(store,'explore',provider,steps=4)
    with Store(path) as store:
        records = advance_provider_run(store,'explore',provider,steps=14)
        assert len(records) == 18
        assert all(r['context']['version'] == 'shared-explore-v1' for r in records)
        assert records[3]['result']['status'] == 'given'
        assert records[-1]['agent_id'] == 'agent_3'
        assert store.replay('explore') == records


def test_dashboard_exploration_selection_records_condition_and_own_feedback(tmp_path):
    from fastapi.testclient import TestClient
    from terrarium.dashboard import create_app
    from test_dashboard import wait_for
    app = create_app(tmp_path/'data',tmp_path/'missing')
    with TestClient(app) as client:
        headers={'X-Control-Token':app.state.control.token}
        result=client.post('/api/runs',headers=headers,json={'world_version':'shared-v1',
            'condition':'exploration','mode':'fake','decisions':18})
        assert result.status_code==202
        run=wait_for(client,headers,result.json()['run_id'])
        assert run['status']=='completed'
        assert run['spec']['condition']=='exploration'
        assert all('Explore your surroundings' in r['context']['instructions'] for r in run['decisions'])
        assert run['decisions'][3]['context']['previous_result']['status']=='picked_up'
        denied=client.post('/api/runs',headers=headers,json={'condition':'exploration'})
        assert denied.status_code==422
