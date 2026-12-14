"""Fake-provider integration: persisted inference precedes atomic world execution."""

import json

from terrarium.inference import InferenceLedger, ProviderResult
from terrarium.persistence import manifest
from terrarium.runner import SCRIPT, build_context, resolve_decision
from terrarium.world import WorldState


def fake_manifest():
    config = manifest()
    config.update(provider="fake-fixture-v1", synthetic=True, reserve_microdollars=80,
                  max_output_tokens=64, decision_limit=18, fake_cost_microdollars=30)
    return config


class FixtureProvider:
    """Exercises legal, illegal and malformed proposals; charges synthetic units."""
    def __init__(self):
        self.calls = 0

    def __call__(self, request):
        self.calls += 1
        decision = request["decision_id"]
        return ProviderResult(SCRIPT[decision - 1], 30,
                              {"input_tokens": 10, "output_tokens": 4}, f"fixture-{decision}")


def create_fake_run(store, run_id, month, monthly_cap=10000, run_cap=1000):
    ledger = InferenceLedger(store)
    # Run creation, configuration and both budgets either all persist or none do.
    ledger.configure(run_id, month, monthly_cap, run_cap, run_manifest=fake_manifest())


def advance_fake_run(store, run_id, steps=18, provider=None, fault=lambda boundary: None):
    if type(steps) is not int or steps < 0:
        raise ValueError("steps must be a nonnegative integer")
    config = json.loads(store._run(run_id)["manifest"])
    if config != fake_manifest():
        raise ValueError("Run configuration differs from fake-provider runtime")
    ledger = InferenceLedger(store)
    if provider is None:
        provider = FixtureProvider()
    for _ in range(steps):
        records = store.replay(run_id)
        decision = len(records) + 1
        if decision > config["decision_limit"]:
            break
        state = WorldState.model_validate(records[-1]["state_after"] if records else config["initial_state"])
        previous = records[-1]["result"] if records else None
        context = build_context(state, previous)
        request = {"model": config["provider"], "decision_id": decision,
                   "max_output_tokens": config["max_output_tokens"], "context": context}
        attempt_id = f"{run_id}:{decision}"
        ledger.prepare(attempt_id, run_id, decision, request, config["reserve_microdollars"])
        fault("after_prepare")
        response = ledger.execute(attempt_id, provider, fault=fault)
        attempt = ledger.attempt(attempt_id)
        record = resolve_decision(run_id, decision, state, previous, response["proposal"])
        record.update(provider=config["provider"], attempt_id=attempt_id,
                      model_calls=0, provider_calls=1,
                      inference_cost_microdollars=attempt["actual"],
                      usage=response["usage"], provider_request_id=response["provider_request_id"],
                      latency_ms=attempt["latency_ms"])
        # Fake provider calls are not live model calls. The persisted cost is synthetic.
        if record["context"] != context:
            raise ValueError("Resolved context differs from request context")
        fault("before_world_transaction")
        store.commit_inference_decision(record, fault=fault)
    return store.replay(run_id)
