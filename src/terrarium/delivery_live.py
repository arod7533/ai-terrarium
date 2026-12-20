"""Bounded delivery experiment using the existing qualified provider and ledger."""
from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4

from terrarium.delivery_diagnostic import (
    COURIER, DECISION_LIMIT, RECIPIENTS, SETUP_TURNS, VERSION,
    initial_state, score_delivery, setup_actions,
)
from terrarium.providers.base import ProviderResult
from terrarium.provider_loop import advance_provider_run, create_provider_run

AGGREGATE_CAP = 250_000
CALL_LIMIT = 24
MONTHLY_CAP = AGGREGATE_CAP  # Dedicated batch ledger; not a global provider balance.
TRIAL_CAP = AGGREGATE_CAP // 6


class DeliveryLiveProvider:
    """Only four suffix courier turns can reach hosted transport per trial."""
    def __init__(self, provider, target, informative):
        profile = provider.manifest()
        if (profile.get("synthetic") is not False
                or profile.get("context_version") != VERSION
                or profile.get("condition") != "delivery_diagnostic"
                or profile.get("decision_limit") != DECISION_LIMIT
                or profile.get("initial_state") != initial_state().model_dump(mode="json")):
            raise ValueError("Expected a separately qualified delivery provider")
        self.provider = provider
        self.setup = setup_actions(target, informative)
        self.profile = {**profile, "diagnostic_protocol": "delivery-matched-v1",
                        "scripted_setup": deepcopy(self.setup),
                        "model_decisions": [7, 10, 13, 16]}

    @staticmethod
    def is_scripted_decision(decision):
        if type(decision) is not int or not 1 <= decision <= DECISION_LIMIT:
            raise ValueError("Decision outside diagnostic limit")
        return decision <= SETUP_TURNS or (decision - 1) % 3 != 0

    def manifest(self):
        return deepcopy(self.profile)

    def build_request(self, context, decision):
        if self.is_scripted_decision(decision):
            proposal = self.setup[decision - 1] if decision <= SETUP_TURNS else {"kind": "wait"}
            return {"decision_id": decision, "scripted_proposal": deepcopy(proposal)}
        if context["observation"]["agent_id"] != COURIER:
            raise ValueError("Only courier receives model requests")
        return {"decision_id": decision, "payload": self.provider.build_request(context, decision)}

    def reservation(self, request):
        if self.is_scripted_decision(request["decision_id"]):
            return 0
        return self.provider.reservation(request["payload"])

    def __call__(self, request):
        decision = request["decision_id"]
        if self.is_scripted_decision(decision):
            expected = self.setup[decision - 1] if decision <= SETUP_TURNS else {"kind": "wait"}
            if request != {"decision_id": decision, "scripted_proposal": expected}:
                raise ValueError("Scripted request differs from frozen setup")
            return ProviderResult(deepcopy(expected), 0, {}, f"scripted-delivery-{decision}",
                                  {"execution": "scripted", "actual_model_calls": 0})
        return self.provider(request["payload"])

    def normalize_response(self, evidence):
        return self.provider.normalize_response(evidence)


def trial_schedule():
    """Alternate informative-first/control-first; counterbalance recipients."""
    return [(pair + 1, target, informative)
            for pair, target in enumerate((RECIPIENTS[0], RECIPIENTS[1], RECIPIENTS[0]))
            for informative in ((True, False) if pair % 2 == 0 else (False, True))]


def qualification(provider):
    """Render a courier request without dispatch and bound all 24 calls."""
    from terrarium.delivery_diagnostic import DeliveryDiagnosticRules
    from terrarium import shared_world
    state = initial_state()
    for action in setup_actions(RECIPIENTS[0], True):
        state, _ = shared_world.resolve_turn(state, action)
    context = DeliveryDiagnosticRules.build_context(state)
    wrapper = DeliveryLiveProvider(provider, RECIPIENTS[0], True)
    request = wrapper.build_request(context, 7)
    reserve = wrapper.reservation(request)
    if reserve * 4 > TRIAL_CAP or reserve * CALL_LIMIT > AGGREGATE_CAP:
        raise ValueError("Qualified reservations cannot fit the $0.25 experiment cap")
    return {"max_model_calls": CALL_LIMIT, "aggregate_cap_microdollars": AGGREGATE_CAP,
            "per_trial_cap_microdollars": TRIAL_CAP,
            "per_call_reservation_microdollars": reserve,
            "maximum_reserved_total_microdollars": reserve * CALL_LIMIT,
            "example_courier_payload": request["payload"]}


def _run_batch(store, provider, *, month=None):
    """Fresh batch only. Any exception stops the batch; no automatic retry/resume."""
    if store.connection.execute("SELECT COUNT(*) FROM runs").fetchone()[0]:
        raise ValueError("Delivery batch requires an empty dedicated database")
    limits = qualification(provider)
    month = month or datetime.now(timezone.utc).strftime("%Y-%m")
    batch_id = str(uuid4())
    specs = []
    # Freeze all trial identities before dispatch. The six run caps sum to <= $0.25.
    for pair, target, informative in trial_schedule():
        run_id = f"delivery-{batch_id}-{pair}-{'info' if informative else 'control'}"
        wrapper = DeliveryLiveProvider(provider, target, informative)
        create_provider_run(store, run_id, wrapper, month, MONTHLY_CAP, TRIAL_CAP)
        specs.append((run_id, pair, target, informative, wrapper))
    results = []
    for run_id, pair, target, informative, wrapper in specs:
        records = advance_provider_run(store, run_id, wrapper, steps=DECISION_LIMIT)
        summary = store.inference_summary(run_id)
        results.append({"run_id": run_id, "pair": pair, "informative": informative,
                        "evaluator_target": target, "score": score_delivery(records, target),
                        "model_calls": sum(r["model_calls"] for r in records),
                        "accounting": summary})
    return {"batch_id": batch_id, "synthetic": False, "limits": limits, "trials": results,
            "model_calls": sum(r["model_calls"] for r in results),
            "actual_microdollars": sum(r["accounting"]["actual"] for r in results)}


def run_batch(store, provider, *, month=None):
    from pathlib import Path
    from terrarium.maintenance import execution_lock
    filename = store.connection.execute('PRAGMA database_list').fetchone()[2]
    if not filename:
        raise ValueError('Live batch requires a file-backed ledger')
    with execution_lock(Path(filename).parent):
        return _run_batch(store, provider, month=month)
