"""Run a bounded observer measurement with a real model.

This script makes one model call to propose findings from a synthetic
fixture run. It uses the existing qualified model/route from 0.2 runs.

Prerequisites:
- OPENROUTER_API_KEY environment variable set
- Network access to openrouter.ai

Usage:
    OPENROUTER_API_KEY=... UV_CACHE_DIR=/tmp/terrarium-uv-cache PYTHONPATH=src \
        uv run python scripts/run_observer_measurement.py

The script:
1. Runs the SHARED_SCRIPT fixture to generate decision records
2. Calls the observer model once to propose findings
3. Compares results to the deterministic baseline
4. Saves a report with cost, latency, and findings
"""

import json
import os
import sys
import time
from pathlib import Path

from terrarium.fixtures import SharedFixtureProvider
from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.observer import (
    run_full_evaluation,
    ScriptedObserverProvider,
    baseline_findings,
)
from terrarium.observer.provider import OpenRouterObserverProvider
from terrarium.providers.openrouter import client_for, PreflightError

# Qualified model/route from 0.2 live evidence
MODEL = "mistralai/mistral-small-3.2-24b-instruct"
ENDPOINT = "deepinfra/fp8"
PROMPT_CEILING = "1.0"  # USD per million tokens
COMPLETION_CEILING = "5.0"
MAX_OUTPUT_TOKENS = 512


def main():
    """Run the bounded observer measurement."""
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        print("Error: OPENROUTER_API_KEY environment variable required", file=sys.stderr)
        sys.exit(1)

    print("=== Observer Measurement ===", file=sys.stderr)
    print(f"Model: {MODEL}", file=sys.stderr)
    print(f"Endpoint: {ENDPOINT}", file=sys.stderr)
    print(f"Max output tokens: {MAX_OUTPUT_TOKENS}", file=sys.stderr)
    print(file=sys.stderr)

    # Step 1: Run the SHARED_SCRIPT fixture to get decision records
    print("Step 1: Running SHARED_SCRIPT fixture...", file=sys.stderr)
    with Store(":memory:") as store:
        fixture_provider = SharedFixtureProvider(decision_limit=18)
        create_provider_run(
            store, "observer-measurement", fixture_provider, "2026-12", 10000, 100_000
        )
        records = advance_provider_run(store, "observer-measurement", fixture_provider)

    print(f"  Generated {len(records)} decision records", file=sys.stderr)

    # Step 2: Run baseline for comparison
    print("Step 2: Computing deterministic baseline...", file=sys.stderr)
    baseline = baseline_findings(records)
    print(f"  Baseline findings: {len(baseline)}", file=sys.stderr)
    for f in baseline:
        print(f"    - {f['claim_type']}: events {f['event_ids']}", file=sys.stderr)

    # Step 3: Create OpenRouter client and observer provider
    print("Step 3: Creating OpenRouter observer provider...", file=sys.stderr)
    try:
        client = client_for(api_key)
        observer_provider = OpenRouterObserverProvider(
            client,
            model=MODEL,
            endpoint=ENDPOINT,
            prompt_ceiling=PROMPT_CEILING,
            completion_ceiling=COMPLETION_CEILING,
            max_output_tokens=MAX_OUTPUT_TOKENS,
        )
        print(f"  Provider manifest: {observer_provider.manifest()}", file=sys.stderr)
    except Exception as e:
        print(f"Error creating provider: {e}", file=sys.stderr)
        sys.exit(1)

    # Step 4: Run the observer with the real model
    print("Step 4: Running observer with real model...", file=sys.stderr)
    start_time = time.time()
    try:
        result = run_full_evaluation(
            "observer-measurement", records, provider=observer_provider
        )
        elapsed_ms = (time.time() - start_time) * 1000
        print(f"  Observer completed in {elapsed_ms:.0f}ms", file=sys.stderr)
    except Exception as e:
        print(f"Error running observer: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # Step 5: Extract and display results
    print("Step 5: Results", file=sys.stderr)
    observer_report = result["observer_report"]
    baseline_comparison = result["baseline_comparison"]
    metrics = result["metrics"]

    print(f"\n=== Observer Findings ===", file=sys.stderr)
    for finding in observer_report.findings:
        print(
            f"  {finding.claim_type}: events {finding.event_ids} "
            f"(confidence {finding.confidence:.2f})",
            file=sys.stderr,
        )
        print(f"    Reasoning: {finding.reasoning[:100]}...", file=sys.stderr)

    print(f"\n=== Baseline Comparison ===", file=sys.stderr)
    print(f"  Baseline counts: {baseline_comparison['baseline_counts']}", file=sys.stderr)
    print(f"  Observer counts: {baseline_comparison['observer_counts']}", file=sys.stderr)
    print(f"  Match: {baseline_comparison['match']}", file=sys.stderr)

    print(f"\n=== Metrics ===", file=sys.stderr)
    print(f"  Unsupported claim rate: {metrics['unsupported_claim_rate']:.2f}", file=sys.stderr)
    print(f"  Valid evidence coverage: {metrics['valid_evidence_coverage']:.2f}", file=sys.stderr)
    print(f"  Review/abstention rate: {metrics['review_abstention_rate']:.2f}", file=sys.stderr)
    print(f"  Baseline match: {metrics['baseline_match']}", file=sys.stderr)

    # Step 6: Save report
    report = {
        "run_id": "observer-measurement",
        "fixture": "SHARED_SCRIPT (18 decisions)",
        "model": MODEL,
        "endpoint": ENDPOINT,
        "observer_provider": observer_provider.manifest(),
        "latency_ms": elapsed_ms,
        "deterministic_summary": {
            "transfers": result["deterministic_summary"]["counts"]["transfers"],
            "claims": result["deterministic_summary"]["counts"]["claims"],
            "executed_claims": result["deterministic_summary"]["counts"]["executed_claims"],
            "unexecuted_claims": result["deterministic_summary"]["counts"]["unexecuted_claims"],
            "rejections": result["deterministic_summary"]["counts"]["rejections"],
        },
        "observer_findings": [
            {
                "claim_type": f.claim_type,
                "event_ids": f.event_ids,
                "confidence": f.confidence,
                "reasoning": f.reasoning,
            }
            for f in observer_report.findings
        ],
        "baseline_findings": baseline,
        "baseline_comparison": baseline_comparison,
        "metrics": metrics,
        "note": "Single bounded model call; no inference ledger accounting (caller responsibility).",
    }

    output_path = Path("docs/releases/0.2.1/observer-measurement.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)
        f.write("\n")

    print(f"\nReport saved to {output_path}", file=sys.stderr)

    # Print JSON to stdout for piping
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()