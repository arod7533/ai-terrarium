#!/usr/bin/env python3
"""Run synthetic delivery checks and export courier contexts; never calls a model."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from terrarium.delivery_diagnostic import (
    COURIER, PARCEL, RECIPIENTS, SETUP_TURNS, DeliveryFixtureProvider, score_delivery,
)
from terrarium.persistence import Store
from terrarium.provider_loop import advance_provider_run, create_provider_run


def run_case(path, target, informative, actions):
    provider = DeliveryFixtureProvider(target, informative, actions)
    with Store(path) as store:
        create_provider_run(store, "delivery", provider, "synthetic-delivery", 10000, 2000)
        advance_provider_run(store, "delivery", provider, steps=7)
    with Store(path) as store:
        records = advance_provider_run(store, "delivery", provider, steps=9)
    calls = provider.calls
    with Store(path, readonly=True) as store:
        assert store.replay("delivery") == records
    assert provider.calls == calls
    return records


def main():
    read = {"kind": "read_message", "object_id": PARCEL}
    cases = []
    with TemporaryDirectory(prefix="terrarium-delivery-") as tmp:
        for pair, target in enumerate((RECIPIENTS[0], RECIPIENTS[1], RECIPIENTS[0])):
            for informative in (True, False):
                actions = [read, {"kind": "give", "object_id": PARCEL, "recipient": target}] if informative else [read]
                records = run_case(Path(tmp) / f"{pair}-{informative}.sqlite", target, informative, actions)
                score = score_delivery(records, target)
                assert score["success"] == informative
                cases.append({"pair": pair + 1, "informative": informative, "score": score,
                              "courier_contexts": [r["context"] for r in records
                                  if r["agent_id"] == COURIER and r["decision_id"] > SETUP_TURNS]})
    print(json.dumps({"synthetic": True, "real_model_calls": 0, "actual_spend_microdollars": 0,
                      "checks_passed": True, "cases": cases,
                      "limitation": "Scripted positive/negative paths validate plumbing, not model comprehension."
                      }, indent=2))


if __name__ == "__main__":
    main()
