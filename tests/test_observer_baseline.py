"""Tests for the deterministic baseline and eval runner."""

import pytest
from terrarium.fixtures import SharedFixtureProvider
from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.observer import (
    run_observer,
    deterministic_summary,
    baseline_findings,
    run_full_evaluation,
    compare_to_baseline,
    get_all_eval_cases,
)


@pytest.fixture
def shared_run_records(tmp_path):
    """Run the SHARED_SCRIPT fixture and return decision records."""
    db_path = tmp_path / "test.sqlite"
    with Store(str(db_path)) as store:
        provider = SharedFixtureProvider(decision_limit=18)
        create_provider_run(store, "test-baseline", provider, "2026-12", 10000, 100_000)
        records = advance_provider_run(store, "test-baseline", provider)
        return records


def test_deterministic_summary(shared_run_records):
    """Verify deterministic summary extracts correct facts."""
    summary = deterministic_summary(shared_run_records)

    # SHARED_SCRIPT has 1 transfer (decision 4, by agent_1)
    assert summary["counts"]["transfers"] == 1

    # SHARED_SCRIPT has 1 claim (decision 2, by agent_2: "I will give...")
    assert summary["counts"]["claims"] >= 1

    # The claim at decision 2 is by agent_2, but the transfer at decision 4 is by agent_1.
    # Different agents, so the claim is NOT executed by the same agent.
    # This fixture demonstrates a transfer, not a claim-executed-by-same-agent scenario.
    assert summary["counts"]["executed_claims"] == 0
    assert summary["counts"]["unexecuted_claims"] >= 1


def test_baseline_findings(shared_run_records):
    """Verify baseline produces findings for transfers and claims."""
    findings = baseline_findings(shared_run_records)

    # Should have at least one transfer_confirmed finding
    transfer_findings = [f for f in findings if f["claim_type"] == "transfer_confirmed"]
    assert len(transfer_findings) >= 1

    # Should have findings for claims
    claim_findings = [
        f
        for f in findings
        if f["claim_type"] in ("valid_claim", "claim_without_execution")
    ]
    assert len(claim_findings) >= 1


def test_compare_to_baseline(shared_run_records):
    """Verify observer can be compared to baseline."""
    observer_report = run_observer("test-baseline", shared_run_records)
    comparison = compare_to_baseline(observer_report, shared_run_records)

    assert "baseline_findings" in comparison
    assert "observer_findings" in comparison
    assert "baseline_counts" in comparison
    assert "observer_counts" in comparison


def test_run_full_evaluation(shared_run_records):
    """Verify full evaluation runs end-to-end."""
    result = run_full_evaluation("test-baseline", shared_run_records)

    assert result["run_id"] == "test-baseline"
    assert "observer_report" in result
    assert "baseline_comparison" in result
    assert "deterministic_summary" in result
    assert "metrics" in result

    metrics = result["metrics"]
    assert "unsupported_claim_rate" in metrics
    assert "valid_evidence_coverage" in metrics
    assert "review_abstention_rate" in metrics
    assert "baseline_match" in metrics


def test_eval_set_structure():
    """Verify eval set has required cases."""
    cases = get_all_eval_cases()

    # Should have at least 6 cases
    assert len(cases) >= 6

    # Should include required case types
    case_types = {case.expected_finding_type for case in cases}
    assert "transfer_confirmed" in case_types
    assert "claim_without_execution" in case_types
    assert "ambiguous_evidence" in case_types

    # All cases should have descriptions
    for case in cases:
        assert case.description
        assert case.scenario
        assert case.case_id
