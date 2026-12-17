"""Bounded scripted and fake-provider decisions with diagnostic JSONL output."""

import json
from collections import Counter
from uuid import uuid4


from terrarium.world import WorldState
from terrarium.decisions import build_context, resolve_decision


def scripted_run() -> list[dict]:
    """In-memory fixture using the same resolver as the durable runner."""
    from terrarium.fixtures import SCRIPT
    run_id = str(uuid4())
    state = WorldState()
    previous_result = None
    records = []
    for decision, proposal in enumerate(SCRIPT, start=1):
        record = resolve_decision(run_id, decision, state, previous_result, proposal)
        record["provider"] = "scripted"
        records.append(record)
        state = WorldState.model_validate(record["state_after"])
        previous_result = record["result"]
    return records


def summarize(records: list[dict], metadata: dict, accounting: dict | None = None) -> dict:
    """Aggregate provider-independent accounting; metadata also covers empty runs."""
    microdollars = sum(record["inference_cost_microdollars"] for record in records)
    summary = {
        "type": "summary",
        "provider": metadata["provider"],
        "synthetic": metadata["synthetic"],
        "decisions": len(records),
        "outcomes": dict(Counter(record["result"]["status"] for record in records)),
        "model_calls": sum(record["model_calls"] for record in records),
        "inference_cost_microdollars": microdollars,
        "inference_cost_usd": microdollars / 1_000_000,
        "cost_scope": "committed_decisions",
    }
    if accounting is not None:
        summary.update(cost_scope="run_attempts", committed_decision_cost_microdollars=microdollars,
                       inference_cost_microdollars=accounting["actual"],
                       inference_cost_usd=accounting["actual"] / 1_000_000,
                       model_calls=accounting["dispatched_attempts"] if not metadata["synthetic"] else 0,
                       attempts=accounting["attempts"], dispatched_attempts=accounting["dispatched_attempts"],
                       unresolved_attempts=accounting["unresolved_attempts"],
                       reserved_microdollars=accounting["reserved"], paused=accounting["paused"])
    if metadata.get("rules_version") == "shared-v1":
        from terrarium.measurements import measure
        summary["metrics"] = measure(records)
    return summary


def main() -> None:
    import argparse
    from terrarium.persistence import Store

    parser = argparse.ArgumentParser(description="Scripted Terrarium runs and offline replay")
    sub = parser.add_subparsers(dest="command")
    for name in ("run", "resume", "replay"):
        command = sub.add_parser(name)
        command.add_argument("--db", required=True)
        command.add_argument("--run-id", required=True)
        if name != "replay":
            command.add_argument("--steps", type=int, default=18)
        if name == "run":
            command.add_argument("--provider", choices=("scripted", "fake", "shared"), default="scripted")
            command.add_argument("--decisions", type=int, choices=(18, 120), default=18)
            command.add_argument("--close-route", action="store_true")
            command.add_argument("--month", help="Explicit accounting period for fake inference, e.g. 2026-12")
    args = parser.parse_args()
    accounting = None
    if args.command is None:
        records = scripted_run()
        metadata = {"provider": "scripted", "synthetic": True}
    else:
        if args.command != "replay" and args.steps < 0:
            parser.error("--steps must be nonnegative")
        with Store(args.db, readonly=args.command == "replay") as store:
            if args.command == "run":
                if (args.close_route or args.decisions != 18) and args.provider != "shared":
                    parser.error("--decisions/--close-route apply to shared-world runs")
                if args.provider == "shared":
                    if not args.month:
                        parser.error("--month is required for synthetic accounting")
                    from terrarium.fixtures import SharedFixtureProvider
                    from terrarium.provider_loop import create_provider_run
                    create_provider_run(store, args.run_id,
                        SharedFixtureProvider(args.decisions, 60 if args.close_route else None),
                        args.month, monthly_cap=10000, run_cap=5000)
                elif args.provider == "fake":
                    if not args.month:
                        parser.error("--month is required for fake-provider runs")
                    from terrarium.fixtures import create_fake_run
                    create_fake_run(store, args.run_id, args.month)
                else:
                    store.create_run(args.run_id)
            if args.command != "replay":
                config = json.loads(store._run(args.run_id)["manifest"])
                if config["provider"] == "shared-fixture-v1":
                    from terrarium.fixtures import SharedFixtureProvider
                    from terrarium.provider_loop import advance_provider_run
                    advance_provider_run(store, args.run_id, SharedFixtureProvider(
                        config["decision_limit"], config["initial_state"]["closure_at"]), args.steps)
                elif config["provider"] == "fake-fixture-v1":
                    from terrarium.fixtures import advance_fake_run
                    advance_fake_run(store, args.run_id, args.steps)
                else:
                    store.advance(args.run_id, args.steps)
            records = store.replay(args.run_id)
            config = json.loads(store._run(args.run_id)["manifest"])
            metadata = {**config, "synthetic": config.get("synthetic", True)}
            accounting = store.inference_summary(args.run_id)
    for record in records:
        print(json.dumps(record))
    print(json.dumps(summarize(records, metadata, accounting)))
