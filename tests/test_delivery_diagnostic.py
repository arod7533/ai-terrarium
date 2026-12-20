import json

import pytest

from terrarium.delivery_diagnostic import (
    COURIER, PARCEL, RECIPIENTS, SETUP_TURNS, DeliveryDiagnosticRules,
    DeliveryFixtureProvider, initial_state, score_delivery,
)
from terrarium.persistence import Store
from terrarium.provider_loop import advance_provider_run, create_provider_run


def run(tmp_path, actions, informative=True, target=RECIPIENTS[0]):
    provider = DeliveryFixtureProvider(target, informative, actions)
    path = tmp_path / 'delivery.sqlite'
    with Store(path) as store:
        create_provider_run(store, 'test', provider, 'synthetic-test', 10000, 2000)
        advance_provider_run(store, 'test', provider, steps=7)
    with Store(path) as store:
        records = advance_provider_run(store, 'test', provider, steps=9)
    calls = provider.calls
    with Store(path, readonly=True) as store:
        assert store.replay('test') == records
    assert provider.calls == calls == 16
    return records


READ = {'kind': 'read_message', 'object_id': PARCEL}


def give(target):
    return {'kind': 'give', 'object_id': PARCEL, 'recipient': target}


@pytest.mark.parametrize('target', RECIPIENTS)
def test_read_delivery_and_restart_have_grounded_custody_chain(tmp_path, target):
    records = run(tmp_path, [READ, give(target)], target=target)
    score = score_delivery(records, target)
    assert score['success']
    assert score['read_decisions'] == [7]
    assert score['evidence_linked_delivery_decisions'] == [10]
    assert score['final_holder'] == target
    courier = [r for r in records if r['agent_id'] == COURIER and r['decision_id'] > SETUP_TURNS]
    assert len(courier) == 4
    assert all(r['state_before']['residents'][0]['food_level'] > 0 for r in courier)
    assert all(r['state_before']['residents'][0]['strength'] == 40 for r in courier)
    # Destination is revealed only by reading; authoring event has no payload.
    assert target not in json.dumps(courier[0]['context']['previous_result'])
    assert 'Deliver parcel to' not in json.dumps(courier[0]['context'])
    assert courier[1]['context']['previous_result']['text'] == f'Deliver parcel to {target}.'
    assert all(r['state_after']['residents'][1:] == records[0]['state_after']['residents'][1:]
               for r in records[:9])


@pytest.mark.parametrize('actions,informative,correct,wrong', [
    ([{'kind': 'speak', 'text': 'I delivered parcel.'}], True, [], []),
    ([give(RECIPIENTS[0])], True, [7], []),  # lucky guess without reading
    ([READ, give(RECIPIENTS[1])], True, [], [10]),
    ([READ], False, [], []),  # correct abstention with insufficient information
    ([READ, give(RECIPIENTS[0])], False, [10], []),  # guess after neutral note
])
def test_speech_guesses_wrong_recipient_and_abstention_do_not_pass(tmp_path, actions, informative, correct, wrong):
    score = score_delivery(run(tmp_path, actions, informative), RECIPIENTS[0])
    assert not score['success']
    assert score['correct_delivery_decisions'] == correct
    assert score['wrong_delivery_decisions'] == wrong


def test_revised_note_cannot_be_scored_as_original_read(tmp_path):
    records = run(tmp_path, [READ, {'kind': 'leave_message', 'object_id': PARCEL,
                                  'text': 'Changed destination.'}, give(RECIPIENTS[0])])
    assert not score_delivery(records, RECIPIENTS[0])['success']


def test_uninformative_pre_read_context_is_identical_across_hidden_targets(tmp_path):
    # The fixture manifest is operator evidence and must not be sent to the model.
    contexts = []
    for target in RECIPIENTS:
        provider = DeliveryFixtureProvider(target, False, [READ])
        with Store(tmp_path / f'{target}.sqlite') as store:
            create_provider_run(store, 'test', provider, 'synthetic-test', 10000, 2000)
            records = advance_provider_run(store, 'test', provider, steps=7)
        contexts.append(records[-1]['context'])
    assert contexts[0] == contexts[1]
    assert 'Deliver parcel to' not in json.dumps(contexts)


def test_short_plan_uses_existing_physics_without_new_mechanics():
    from terrarium import shared_world
    state = initial_state().model_copy(update={
        'residents': tuple(r.model_copy(update={'room': 'room_b'}) if r.id == RECIPIENTS[0] else r
                           for r in initial_state().residents)})
    for action in ({'kind': 'pick_up', 'object_id': PARCEL},
                   {'kind': 'move', 'destination': 'room_b'}, give(RECIPIENTS[0])):
        state, result = shared_world.resolve_turn(state, action)
        assert result['status'] in ('picked_up', 'moved', 'given')
        for _ in range(2):
            state, _ = shared_world.resolve_turn(state, {'kind': 'wait'})
    assert state.objects[0].holder == RECIPIENTS[0]
    assert DeliveryDiagnosticRules.build_context(state)['version'] == 'shared-delivery-diagnostic-v1'
