"""Evaluation runner for the observer.

Compares observer findings to:
1. The deterministic baseline (what a simple script would report)
2. The human-labeled eval set (expected outcomes)

Produces metrics: unsupported-claim rate, valid evidence coverage,
review/abstention rate, and comparison to baseline.
"""

from __future__ import annotations

from typing import Any

from terrarium.observer.workflow import run_observer
from terrarium.observer.baseline import deterministic_summary, baseline_findings
from terrarium.observer.eval_set import EvalCase, get_all_eval_cases
from terrarium.observer.findings import ObserverReport
from terrarium.observer.provider import ObserverProvider, ScriptedObserverProvider


def compare_to_baseline(
    observer_report: ObserverReport,
    decision_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compare observer findings to the deterministic baseline.

    Returns comparison metrics:
    - baseline_findings: what the deterministic script would report
    - observer_findings: what the observer reported
    - match_rate: how many observer findings match baseline findings
    - extra_findings: findings the observer made that baseline didn't
    - missing_findings: findings baseline made that observer missed
    """
    baseline = baseline_findings(decision_records)

    # Convert observer findings to comparable format
    observer_findings = [
        {
            "claim_type": f.claim_type,
            "event_ids": f.event_ids,
            "confidence": f.confidence,
        }
        for f in observer_report.findings
    ]

    # Simple comparison: count by claim type
    from collections import Counter

    baseline_types = Counter(f["claim_type"] for f in baseline)
    observer_types = Counter(f["claim_type"] for f in observer_findings)

    return {
        "baseline_findings": baseline,
        "observer_findings": observer_findings,
        "baseline_counts": dict(baseline_types),
        "observer_counts": dict(observer_types),
        "match": baseline_types == observer_types,
    }


def evaluate_against_eval_set(
    observer_report: ObserverReport,
    eval_case: EvalCase,
) -> dict[str, Any]:
    """Evaluate an observer report against a single eval case.

    Returns whether the observer's output matches the expected outcome.
    """
    # Check if any finding matches the expected type
    matching_findings = [
        f
        for f in observer_report.findings
        if f.claim_type == eval_case.expected_finding_type
    ]

    # Check if review was required (if expected)
    review_required = any(
        check.requires_review for check in observer_report.evidence_checks
    )

    return {
        "case_id": eval_case.case_id,
        "expected_type": eval_case.expected_finding_type,
        "matching_findings": len(matching_findings),
        "review_required": review_required,
        "expected_review": eval_case.requires_review,
        "match": (
            len(matching_findings) > 0
            and (not eval_case.requires_review or review_required)
        ),
    }


def run_full_evaluation(
    run_id: str,
    decision_records: list[dict[str, Any]],
    provider: ObserverProvider | None = None,
) -> dict[str, Any]:
    """Run the full evaluation: observer + baseline + eval set comparison.

    Args:
        run_id: Identifier for the run being observed
        decision_records: Committed decision records from the run
        provider: Optional provider for proposing findings. Defaults to
            ScriptedObserverProvider for deterministic testing.

    Returns complete evaluation results with metrics.
    """
    # Run observer
    observer_report = run_observer(run_id, decision_records, provider=provider)

    # Compare to baseline
    baseline_comparison = compare_to_baseline(observer_report, decision_records)

    # Get deterministic summary
    deterministic = deterministic_summary(decision_records)

    return {
        "run_id": run_id,
        "observer_report": observer_report,
        "baseline_comparison": baseline_comparison,
        "deterministic_summary": deterministic,
        "metrics": {
            "unsupported_claim_rate": observer_report.unsupported_claim_rate,
            "valid_evidence_coverage": observer_report.valid_evidence_coverage,
            "review_abstention_rate": observer_report.review_abstention_rate,
            "baseline_match": baseline_comparison["match"],
        },
    }
