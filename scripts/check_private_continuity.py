#!/usr/bin/env python3
"""Offline memory diagnostic. Uses synthetic responses only; never reads credentials."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from terrarium.fixtures import SharedFixtureProvider
from terrarium.persistence import Store
from terrarium.private_continuity import ContinuityWorld
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.providers.base import ProviderResult

MARKER = "diagnostic-seed-cedar-17"


class DiagnosticProvider(SharedFixtureProvider):
    def __init__(self):
        super().__init__(decision_limit=7)
        self.profile.update(context_version="shared-continuity-v1",
                            initial_state=ContinuityWorld.model_validate(
                                self.profile["initial_state"]).model_dump(mode="json"),
                            provider="private-continuity-diagnostic-v1",
                            script="explicit-save-exposure-clear-v1")

    def __call__(self, request):
        self.calls += 1
        turn = request["decision_id"]
        proposal = {"kind": "wait"}
        if turn == 1:
            proposal = {"kind": "update_private_record", "text": MARKER}
        elif turn == 4:
            proposal = {"kind": "update_private_record", "text": ""}
        return ProviderResult(proposal, 30, {"input_tokens": 10, "output_tokens": 4}, f"diagnostic-{turn}")


def diagnose(path):
    provider = DiagnosticProvider()
    with Store(path) as store:
        create_provider_run(store, "private-diagnostic", provider, "synthetic-private-diagnostic", 10000, 1000)
        advance_provider_run(store, "private-diagnostic", provider, steps=1)
    # Close and reopen the actual SQLite store before subsequent exposure.
    with Store(path) as store:
        advance_provider_run(store, "private-diagnostic", provider, steps=6)
        records = store.replay("private-diagnostic")
    checks = {
        "saved": records[0]["state_after"]["private_records"][0]["text"] == MARKER,
        "other_residents_not_exposed": all(records[i]["context"]["private_record"] is None for i in (1, 2, 4, 5)),
        "owner_exposed_after_restart": records[3]["context"]["private_record"] == {"revision": 1, "text": MARKER},
        "clear_exposed_on_next_turn": records[6]["context"]["private_record"] == {"revision": 2, "text": ""},
        "not_public_event_text": all(MARKER not in json.dumps(d["state_after"]["events"]) for d in records),
    }
    calls = provider.calls
    with Store(path, readonly=True) as store:
        checks["readonly_replay_equal"] = store.replay("private-diagnostic") == records
    checks["replay_no_calls"] = provider.calls == calls
    return {"synthetic": True, "real_model_calls": 0, "decisions": len(records),
            "synthetic_cost_microdollars": sum(d["inference_cost_microdollars"] for d in records),
            "checks": checks, "passed": all(checks.values()),
            "limitation": "Tests save/exposure plumbing, not model comprehension or spontaneous memory use."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, help="Fresh SQLite path; existing run is never replaced")
    result = diagnose(parser.parse_args().db)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
