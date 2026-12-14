"""Provider-neutral loop: persisted inference precedes atomic world execution."""

import json

from terrarium.inference import InferenceLedger
from terrarium.decisions import build_context, resolve_decision
from terrarium.providers.base import Provider
from terrarium.world import WorldState


def create_provider_run(store, run_id, provider: Provider, month, monthly_cap, run_cap):
    InferenceLedger(store).configure(run_id, month, monthly_cap, run_cap,
                                     run_manifest=provider.manifest())

def advance_provider_run(store, run_id, provider: Provider, steps=18, fault=lambda boundary: None):
    if type(steps) is not int or steps < 0:
        raise ValueError("steps must be a nonnegative integer")
    config = json.loads(store._run(run_id)["manifest"])
    if config != provider.manifest():
        raise ValueError("Run configuration differs from provider runtime")
    ledger = InferenceLedger(store)
    for _ in range(steps):
        records = store.replay(run_id)
        decision = len(records) + 1
        if decision > config["decision_limit"]:
            break
        state = WorldState.model_validate(records[-1]["state_after"] if records else config["initial_state"])
        previous = records[-1]["result"] if records else None
        context = build_context(state, previous)
        request = provider.build_request(context, decision)
        attempt_id = f"{run_id}:{decision}"
        ledger.prepare(attempt_id, run_id, decision, request, provider.reservation(request))
        fault("after_prepare")
        response = ledger.execute(attempt_id, provider, fault=fault)
        attempt = ledger.attempt(attempt_id)
        record = resolve_decision(run_id, decision, state, previous, response["proposal"])
        record.update(provider=config["provider"], attempt_id=attempt_id,
                      model_calls=int(not config["synthetic"]), provider_calls=1,
                      inference_cost_microdollars=attempt["actual"],
                      usage=response["usage"], provider_request_id=response["provider_request_id"],
                      provider_metadata=response.get("metadata", {}),
                      latency_ms=attempt["latency_ms"])
        if record["context"] != context:
            raise ValueError("Resolved context differs from request context")
        fault("before_world_transaction")
        store.commit_inference_decision(record, fault=fault)
    return store.replay(run_id)
