"""Tests for the observer provider integration.

Verifies that:
- ScriptedObserverProvider produces deterministic findings matching baseline
- The workflow accepts and uses a custom provider
- The provider can be injected for testing
"""

import pytest
from terrarium.fixtures import SharedFixtureProvider, SHARED_SCRIPT
from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.observer import (
    run_observer,
    run_full_evaluation,
    ScriptedObserverProvider,
    baseline_findings,
)
from terrarium.observer.provider import ObserverResponse, ObserverFindingProposal


@pytest.fixture
def shared_run_records(tmp_path):
    """Run the SHARED_SCRIPT fixture and return decision records."""
    db_path = tmp_path / "test.sqlite"
    with Store(str(db_path)) as store:
        provider = SharedFixtureProvider(decision_limit=18)
        create_provider_run(
            store, "test-observer-provider-run", provider, "2026-12", 10000, 100_000
        )
        records = advance_provider_run(store, "test-observer-provider-run", provider)
        return records


def test_scripted_provider_manifest():
    """Verify the scripted provider has a valid manifest."""
    provider = ScriptedObserverProvider()
    manifest = provider.manifest()

    assert manifest["provider"] == "scripted-observer-v1"
    assert manifest["synthetic"] is True
    assert "description" in manifest


def test_scripted_provider_matches_baseline(shared_run_records):
    """Verify the scripted provider produces the same findings as baseline."""
    provider = ScriptedObserverProvider()
    provider_findings = provider.propose(shared_run_records)
    baseline = baseline_findings(shared_run_records)

    # Same number of findings
    assert len(provider_findings) == len(baseline)

    # Same claim types in the same order
    provider_types = [f.claim_type for f in provider_findings]
    baseline_types = [b["claim_type"] for b in baseline]
    assert provider_types == baseline_types

    # Same event IDs
    provider_ids = [f.event_ids for f in provider_findings]
    baseline_ids = [b["event_ids"] for b in baseline]
    assert provider_ids == baseline_ids


def test_workflow_accepts_custom_provider(shared_run_records):
    """Verify the workflow uses the provided provider."""
    provider = ScriptedObserverProvider()
    report = run_observer("test-run", shared_run_records, provider=provider)

    # Should have findings from the provider
    assert len(report.findings) > 0

    # Findings should match the baseline (since scripted provider matches it)
    baseline = baseline_findings(shared_run_records)
    assert len(report.findings) == len(baseline)


def test_workflow_defaults_to_scripted_provider(shared_run_records):
    """Verify the workflow uses scripted provider by default."""
    report = run_observer("test-run", shared_run_records)

    # Should have findings (from default scripted provider)
    assert len(report.findings) > 0

    # Should match baseline
    baseline = baseline_findings(shared_run_records)
    assert len(report.findings) == len(baseline)


def test_full_evaluation_accepts_provider(shared_run_records):
    """Verify the full evaluation accepts a provider."""
    provider = ScriptedObserverProvider()
    result = run_full_evaluation("test-run", shared_run_records, provider=provider)

    assert result["run_id"] == "test-run"
    assert "observer_report" in result
    assert "baseline_comparison" in result
    assert "metrics" in result

    # Baseline should match since scripted provider matches it
    assert result["metrics"]["baseline_match"] is True


def test_observer_response_parsing():
    """Verify the observer response model parses correctly."""
    data = {
        "findings": [
            {
                "claim_type": "transfer_confirmed",
                "event_ids": [4],
                "confidence": 0.9,
                "reasoning": "Object was given at decision 4.",
            }
        ],
        "reasoning": "Analyzed the event record.",
    }

    response = ObserverResponse.model_validate(data)

    assert len(response.findings) == 1
    assert response.findings[0].claim_type == "transfer_confirmed"
    assert response.findings[0].event_ids == [4]
    assert response.findings[0].confidence == 0.9
    assert response.reasoning == "Analyzed the event record."


def test_observer_finding_proposal_validation():
    """Verify finding proposal validation."""
    # Valid proposal
    proposal = ObserverFindingProposal(
        claim_type="valid_claim",
        event_ids=[1, 2],
        confidence=0.8,
        reasoning="Test reasoning",
    )
    assert proposal.claim_type == "valid_claim"

    # Invalid confidence should raise
    with pytest.raises(ValueError):
        ObserverFindingProposal(
            claim_type="valid_claim",
            event_ids=[1],
            confidence=1.5,  # Out of range
            reasoning="Test",
        )