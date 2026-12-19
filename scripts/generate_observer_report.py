"""Generate a reproducible observer report.

Runs the observer on the SHARED_SCRIPT fixture and produces a report
with metrics comparing observer output to the deterministic baseline.

Usage:
    UV_CACHE_DIR=/tmp/terrarium-uv-cache uv run python scripts/generate_observer_report.py
"""

import json
import sys
from pathlib import Path

from terrarium.fixtures import SharedFixtureProvider
from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.observer import run_full_evaluation


def main():
    """Generate and print the observer report."""
    # Run the SHARED_SCRIPT fixture
    with Store(":memory:") as store:
        provider = SharedFixtureProvider(decision_limit=18)
        create_provider_run(
            store, "observer-report", provider, "2026-12", 10000, 100_000
        )
        records = advance_provider_run(store, "observer-report", provider)

    # Run full evaluation
    result = run_full_evaluation("observer-report", records)

    # Extract key metrics
    report = {
        "run_id": result["run_id"],
        "fixture": "SHARED_SCRIPT (18 decisions)",
        "deterministic_summary": {
            "transfers": result["deterministic_summary"]["counts"]["transfers"],
            "claims": result["deterministic_summary"]["counts"]["claims"],
            "executed_claims": result["deterministic_summary"]["counts"][
                "executed_claims"
            ],
            "unexecuted_claims": result["deterministic_summary"]["counts"][
                "unexecuted_claims"
            ],
            "rejections": result["deterministic_summary"]["counts"]["rejections"],
        },
        "observer_metrics": {
            "unsupported_claim_rate": result["metrics"]["unsupported_claim_rate"],
            "valid_evidence_coverage": result["metrics"]["valid_evidence_coverage"],
            "review_abstention_rate": result["metrics"]["review_abstention_rate"],
            "baseline_match": result["metrics"]["baseline_match"],
        },
        "baseline_comparison": {
            "baseline_counts": result["baseline_comparison"]["baseline_counts"],
            "observer_counts": result["baseline_comparison"]["observer_counts"],
            "match": result["baseline_comparison"]["match"],
        },
        "note": "Scripted fixture run; no model inference. Observer propose_findings is a stub. "
        "Live provider measurement requires separate authorization.",
    }

    # Print report
    print(json.dumps(report, indent=2))

    # Save to file
    output_path = Path("docs/releases/0.2.1/observer-report.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(report, f, indent=2)
        f.write("\n")

    print(f"\nReport saved to {output_path}", file=sys.stderr)


if __name__ == "__main__":
    main()
