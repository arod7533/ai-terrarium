"""Run matched memory comparison.

Executes two runs with identical world state and prompts:
- memory_on: exploration + private notebook
- memory_off: exploration without private notebook

Compares action patterns, note usage, and continuity claims.

Usage:
    UV_CACHE_DIR=/tmp/terrarium-uv-cache PYTHONPATH=src \
        uv run python scripts/run_memory_comparison.py
"""

import json
import sys
from pathlib import Path

from terrarium.fixtures import SharedFixtureProvider
from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.memory_metrics import compare_runs, analyze_decisions


def run_memory_condition(store, run_id, condition, decisions=18):
    """Run a single memory condition with scripted provider."""
    provider = SharedFixtureProvider(decision_limit=decisions)
    provider.profile.update(condition=condition)

    create_provider_run(store, run_id, provider, "2026-12", 10000, 100_000)
    records = advance_provider_run(store, run_id, provider)
    return records


def main():
    """Run matched memory comparison."""
    print("=== Memory Comparison ===", file=sys.stderr)
    print("Running matched pair: memory_on vs memory_off", file=sys.stderr)
    print("18 decisions each, scripted provider (free)", file=sys.stderr)
    print(file=sys.stderr)

    with Store(":memory:") as store:
        # Run memory_on condition
        print("Step 1: Running memory_on condition...", file=sys.stderr)
        memory_on_records = run_memory_condition(store, "memory-on-test", "memory_on")
        print(f"  Completed {len(memory_on_records)} decisions", file=sys.stderr)

        # Run memory_off condition
        print("Step 2: Running memory_off condition...", file=sys.stderr)
        memory_off_records = run_memory_condition(store, "memory-off-test", "memory_off")
        print(f"  Completed {len(memory_off_records)} decisions", file=sys.stderr)

    # Analyze both runs
    print("Step 3: Analyzing results...", file=sys.stderr)
    comparison = compare_runs(memory_on_records, memory_off_records)

    # Generate report
    report = {
        "comparison": "memory_on vs memory_off",
        "decisions": 18,
        "provider": "scripted-fixture",
        "memory_on": {
            "counts": comparison["memory_on"]["counts"],
            "continuity_claims": comparison["memory_on"]["continuity_claims"],
            "object_tracking": comparison["memory_on"]["object_tracking"],
            "social_references": comparison["memory_on"]["social_references"],
        },
        "memory_off": {
            "counts": comparison["memory_off"]["counts"],
            "continuity_claims": comparison["memory_off"]["continuity_claims"],
            "object_tracking": comparison["memory_off"]["object_tracking"],
            "social_references": comparison["memory_off"]["social_references"],
        },
        "differences": comparison["differences"],
        "note": "Scripted provider; demonstrates comparison design. Live runs require authorization.",
    }

    # Print report
    print(json.dumps(report, indent=2))

    # Save to file
    output_path = Path("docs/releases/0.3/memory-comparison-scripted.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)
        f.write("\n")

    print(f"\nReport saved to {output_path}", file=sys.stderr)

    # Summary
    print("\n=== Summary ===", file=sys.stderr)
    print(f"Continuity claims: memory_on={comparison['memory_on']['counts']['continuity_claims']}, "
          f"memory_off={comparison['memory_off']['counts']['continuity_claims']}", file=sys.stderr)
    print(f"Object tracking: memory_on={comparison['memory_on']['counts']['object_tracking']}, "
          f"memory_off={comparison['memory_off']['counts']['object_tracking']}", file=sys.stderr)
    print(f"Social references: memory_on={comparison['memory_on']['counts']['social_references']}, "
          f"memory_off={comparison['memory_off']['counts']['social_references']}", file=sys.stderr)
    print(f"Message writes: memory_on={comparison['memory_on']['counts']['message_writes']}, "
          f"memory_off={comparison['memory_off']['counts']['message_writes']}", file=sys.stderr)
    print(f"Memory updates: memory_on={comparison['memory_on']['counts']['memory_updates']}, "
          f"memory_off={comparison['memory_off']['counts']['memory_updates']}", file=sys.stderr)


if __name__ == "__main__":
    main()