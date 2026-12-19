"""Tests for the read-only observer workflow.

Uses synthetic fixtures to verify the observer can distinguish:
- True transfers
- Claims without execution
- Ambiguous/rejected evidence
"""

import pytest
from terrarium.fixtures import SharedFixtureProvider, SHARED_SCRIPT
from terrarium.persistence import Store
from terrarium.provider_loop import create_provider_run, advance_provider_run
from terrarium.observer import (
    run_observer,
    extract_events,
    extract_transfers,
    extract_claims,
    check_finding,
)
from terrarium.observer.findings import Finding


@pytest.fixture
def shared_run_records(tmp_path):
    """Run the SHARED_SCRIPT fixture and return decision records."""
    db_path = tmp_path / "test.sqlite"
    with Store(str(db_path)) as store:
        provider = SharedFixtureProvider(decision_limit=18)
        create_provider_run(
            store, "test-observer-run", provider, "2026-12", 10000, 100_000
        )
        records = advance_provider_run(store, "test-observer-run", provider)
        return records


def test_extract_events(shared_run_records):
    """Verify events are extracted from decision records."""
    events = extract_events(shared_run_records)
    assert len(events) > 0

    # Check that we have events for the expected statuses
    statuses = {e.status for e in events}
    assert "spoke" in statuses
    assert "given" in statuses
    assert "moved" in statuses


def test_extract_transfers(shared_run_records):
    """Verify transfer events are extracted."""
    transfers = extract_transfers(shared_run_records)
    assert len(transfers) > 0

    # The SHARED_SCRIPT has a give at decision_id 4
    # Check that we have at least one transfer
    assert len(transfers) >= 1
    # Verify the transfer has the expected structure
    transfer = transfers[0]
    assert "object_id" in transfer
    assert "recipient" in transfer
    assert "decision_id" in transfer


def test_extract_claims(shared_run_records):
    """Verify claim events are extracted."""
    claims = extract_claims(shared_run_records)

    # The SHARED_SCRIPT has a claim at decision_id 2
    # Check that we have at least one claim
    assert len(claims) >= 1
    # Verify the claim has the expected structure
    claim = claims[0]
    assert "text" in claim
    assert "decision_id" in claim


def test_observer_workflow(shared_run_records):
    """Verify the observer workflow runs end-to-end."""
    report = run_observer("test-observer-run", shared_run_records)

    assert report.run_id == "test-observer-run"
    assert isinstance(report.findings, list)
    assert isinstance(report.evidence_checks, list)
    assert 0.0 <= report.unsupported_claim_rate <= 1.0
    assert 0.0 <= report.valid_evidence_coverage <= 1.0
    assert 0.0 <= report.review_abstention_rate <= 1.0


def test_evidence_check_transfer_confirmed(shared_run_records):
    """Verify evidence checker validates transfer_confirmed findings."""
    # Find an actual transfer to cite
    transfers = extract_transfers(shared_run_records)
    assert len(transfers) > 0
    transfer_decision_id = transfers[0]["decision_id"]

    finding = Finding(
        claim_type="transfer_confirmed",
        event_ids=[transfer_decision_id],
        confidence=0.9,
        reasoning=f"Object was given at decision {transfer_decision_id}.",
    )

    check = check_finding(finding, shared_run_records)
    # Transfers always require review per ADR 005
    assert check.requires_review is True
    # Should be valid since the decision exists and is a transfer
    assert check.valid is True


def test_evidence_check_missing_event(shared_run_records):
    """Verify evidence checker catches missing event IDs."""
    finding = Finding(
        claim_type="transfer_confirmed",
        event_ids=[999],  # Non-existent turn
        confidence=0.9,
        reasoning="This should fail.",
    )

    check = check_finding(finding, shared_run_records)
    assert check.valid is False
    assert any("do not exist" in issue for issue in check.issues)


def test_evidence_check_low_confidence(shared_run_records):
    """Verify low confidence requires review."""
    finding = Finding(
        claim_type="valid_claim",
        event_ids=[2],
        confidence=0.5,  # Below threshold
        reasoning="Low confidence finding.",
    )

    check = check_finding(finding, shared_run_records)
    assert check.requires_review is True
    assert any("Low confidence" in issue for issue in check.issues)
