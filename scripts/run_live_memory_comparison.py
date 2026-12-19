"""Run live matched memory comparison.

Executes two runs with identical world state and prompts:
- memory_on: exploration + private notebook
- memory_off: exploration without private notebook

Uses OpenRouter with the qualified model/route from 0.2 runs.
Requires OPENROUTER_API_KEY environment variable.

Usage:
    OPENROUTER_API_KEY=... UV_CACHE_DIR=/tmp/terrarium-uv-cache PYTHONPATH=src \
        uv run python scripts/run_live_memory_comparison.py
"""

import json
import os
import sys
import time
from pathlib import Path

from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.memory_metrics import compare_runs
from terrarium.providers.openrouter import client_for, PreflightError

# Qualified model/route from 0.2 live evidence
MODEL = "mistralai/mistral-small-3.2-24b-instruct"
ENDPOINT = "deepinfra/fp8"
PROMPT_CEILING = "1.0"  # USD per million tokens
COMPLETION_CEILING = "5.0"
MAX_OUTPUT_TOKENS = 256
DECISIONS = 18


def run_memory_condition(store, run_id, condition, provider):
    """Run a single memory condition with live provider."""
    create_provider_run(store, run_id, provider, "2026-12", 10000, 100_000)
    records = advance_provider_run(store, run_id, provider)
    return records


def main():
    """Run live matched memory comparison."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY environment variable required", file=sys.stderr)
        sys.exit(1)

    print("=== Live Memory Comparison ===", file=sys.stderr)
    print(f"Model: {MODEL}", file=sys.stderr)
    print(f"Endpoint: {ENDPOINT}", file=sys.stderr)
    print(f"Decisions: {DECISIONS} per condition", file=sys.stderr)
    print("Estimated cost: ~$0.02 total (two runs)", file=sys.stderr)
    print(file=sys.stderr)

    try:
        client = client_for(api_key)
    except Exception as e:
        print(f"Error creating client: {e}", file=sys.stderr)
        sys.exit(1)

    with Store(":memory:") as store:
        # Run memory_on condition (using exploration + private continuity)
        print("Step 1: Running memory_on condition (exploration + private notebook)...", file=sys.stderr)
        from terrarium.private_continuity import ContinuityWorld, ContinuityRules
        from terrarium.providers.openrouter import OpenRouterProvider

        memory_on_provider = OpenRouterProvider.preflight(
            client,
            model=MODEL,
            endpoint=ENDPOINT,
            mode="tools",
            prompt_ceiling=PROMPT_CEILING,
            completion_ceiling=COMPLETION_CEILING,
            max_output_tokens=MAX_OUTPUT_TOKENS,
            decision_limit=DECISIONS,
            world_version="shared-v1",
            condition="private_continuity",
        )
        start_time = time.time()
        memory_on_records = run_memory_condition(store, "memory-on-live", "private_continuity", memory_on_provider)
        memory_on_time = (time.time() - start_time) * 1000
        print(f"  Completed {len(memory_on_records)} decisions in {memory_on_time:.0f}ms", file=sys.stderr)

        # Run memory_off condition (using exploration without memory)
        print("Step 2: Running memory_off condition (exploration only)...", file=sys.stderr)

        memory_off_provider = OpenRouterProvider.preflight(
            client,
            model=MODEL,
            endpoint=ENDPOINT,
            mode="tools",
            prompt_ceiling=PROMPT_CEILING,
            completion_ceiling=COMPLETION_CEILING,
            max_output_tokens=MAX_OUTPUT_TOKENS,
            decision_limit=DECISIONS,
            world_version="shared-v1",
            condition="exploration",
        )
        start_time = time.time()
        memory_off_records = run_memory_condition(store, "memory-off-live", "exploration", memory_off_provider)
        memory_off_time = (time.time() - start_time) * 1000
        print(f"  Completed {len(memory_off_records)} decisions in {memory_off_time:.0f}ms", file=sys.stderr)

    # Analyze both runs
    print("Step 3: Analyzing results...", file=sys.stderr)
    comparison = compare_runs(memory_on_records, memory_off_records)

    # Calculate costs
    memory_on_cost = sum(r.get("inference_cost_microdollars", 0) for r in memory_on_records)
    memory_off_cost = sum(r.get("inference_cost_microdollars", 0) for r in memory_off_records)

    # Generate report
    report = {
        "comparison": "memory_on vs memory_off (live)",
        "model": MODEL,
        "endpoint": ENDPOINT,
        "decisions": DECISIONS,
        "latency_ms": {
            "memory_on": memory_on_time,
            "memory_off": memory_off_time,
        },
        "cost_microdollars": {
            "memory_on": memory_on_cost,
            "memory_off": memory_off_cost,
            "total": memory_on_cost + memory_off_cost,
        },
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
        "note": "Live model comparison; demonstrates memory effects on real behavior.",
    }

    # Print report
    print(json.dumps(report, indent=2))

    # Save to file
    output_path = Path("docs/releases/0.3/memory-comparison-live.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)
        f.write("\n")

    print(f"\nReport saved to {output_path}", file=sys.stderr)

    # Summary
    print("\n=== Summary ===", file=sys.stderr)
    print(f"Cost: memory_on=${memory_on_cost/1e6:.6f}, memory_off=${memory_off_cost/1e6:.6f}, total=${(memory_on_cost+memory_off_cost)/1e6:.6f}", file=sys.stderr)
    print(f"Continuity claims: memory_on={comparison['memory_on']['counts']['continuity_claims']}, "
          f"memory_off={comparison['memory_off']['counts']['continuity_claims']}", file=sys.stderr)
    print(f"Object tracking: memory_on={comparison['memory_on']['counts']['object_tracking']}, "
          f"memory_off={comparison['memory_off']['counts']['object_tracking']}", file=sys.stderr)
    print(f"Social references: memory_on={comparison['memory_on']['counts']['social_references']}, "
          f"memory_off={comparison['memory_off']['counts']['social_references']}", file=sys.stderr)
    print(f"Note writes: memory_on={comparison['memory_on']['counts']['note_writes']}, "
          f"memory_off={comparison['memory_off']['counts']['note_writes']}", file=sys.stderr)
    print(f"Memory updates: memory_on={comparison['memory_on']['counts']['memory_updates']}, "
          f"memory_off={comparison['memory_off']['counts']['memory_updates']}", file=sys.stderr)


if __name__ == "__main__":
    main()