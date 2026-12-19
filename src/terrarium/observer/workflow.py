"""LangGraph observer workflow.

Pipeline: read event slice → propose typed findings → check evidence → publish or review.

The observer is read-only and never mutates the world or enters inhabitant prompts.
Graph state is never used as domain truth; all findings are validated against
committed event records.
"""

from __future__ import annotations

from typing import Any, TypedDict

from langgraph.graph import StateGraph, END

from terrarium.observer.findings import EvidenceCheck, Finding, ObserverReport
from terrarium.observer.events import extract_events
from terrarium.observer.evidence import check_all_findings
from terrarium.observer.provider import ObserverProvider, ScriptedObserverProvider


class ObserverState(TypedDict):
    """State flowing through the observer workflow."""

    run_id: str
    decision_records: list[dict[str, Any]]
    events: list[dict[str, Any]]
    findings: list[Finding]
    evidence_checks: list[EvidenceCheck]
    report: ObserverReport | None
    provider: ObserverProvider | None


def read_events(state: ObserverState) -> ObserverState:
    """Extract events from decision records."""
    from terrarium.observer.events import extract_events

    events = extract_events(state["decision_records"])
    return {
        **state,
        "events": [e.model_dump() for e in events],
    }


def propose_findings(state: ObserverState) -> ObserverState:
    """Propose typed findings based on events.

    Uses the configured provider to propose findings. The default
    scripted provider returns deterministic baseline findings for testing.
    """
    provider = state.get("provider") or ScriptedObserverProvider()
    findings = provider.propose(state["decision_records"])
    return {**state, "findings": findings}


def check_evidence(state: ObserverState) -> ObserverState:
    """Validate findings against committed event records."""
    checks = check_all_findings(state["findings"], state["decision_records"])
    return {**state, "evidence_checks": checks}


def route_outcome(state: ObserverState) -> str:
    """Route to publish or review based on evidence checks."""
    if not state["evidence_checks"]:
        return "publish"

    # If any check requires review, route to review
    if any(check.requires_review for check in state["evidence_checks"]):
        return "review"

    # If any check is invalid, route to review
    if any(not check.valid for check in state["evidence_checks"]):
        return "review"

    return "publish"


def publish_report(state: ObserverState) -> ObserverState:
    """Publish the observer report."""
    # Calculate metrics
    total_findings = len(state["findings"])
    if total_findings == 0:
        unsupported_rate = 0.0
        valid_coverage = 0.0
        review_rate = 0.0
    else:
        invalid_checks = sum(1 for c in state["evidence_checks"] if not c.valid)
        unsupported_rate = invalid_checks / total_findings

        valid_checks = sum(1 for c in state["evidence_checks"] if c.valid)
        valid_coverage = valid_checks / total_findings

        review_checks = sum(1 for c in state["evidence_checks"] if c.requires_review)
        review_rate = review_checks / total_findings

    report = ObserverReport(
        run_id=state["run_id"],
        findings=state["findings"],
        evidence_checks=state["evidence_checks"],
        unsupported_claim_rate=unsupported_rate,
        valid_evidence_coverage=valid_coverage,
        review_abstention_rate=review_rate,
        latency_ms={},  # To be measured
        cost_microdollars=0,  # To be measured
    )
    return {**state, "report": report}


def build_observer_graph():
    """Build the LangGraph observer workflow."""
    graph = StateGraph(ObserverState)

    graph.add_node("read_events", read_events)
    graph.add_node("propose_findings", propose_findings)
    graph.add_node("check_evidence", check_evidence)
    graph.add_node("publish_report", publish_report)

    graph.set_entry_point("read_events")
    graph.add_edge("read_events", "propose_findings")
    graph.add_edge("propose_findings", "check_evidence")

    # Conditional routing based on evidence checks
    graph.add_conditional_edges(
        "check_evidence",
        route_outcome,
        {
            "publish": "publish_report",
            "review": "publish_report",  # Review is optional operator action
        },
    )

    graph.add_edge("publish_report", END)

    return graph.compile()


def run_observer(
    run_id: str,
    decision_records: list[dict[str, Any]],
    provider: ObserverProvider | None = None,
) -> ObserverReport:
    """Run the observer workflow on a run's decision records.

    Args:
        run_id: Identifier for the run being observed
        decision_records: Committed decision records from the run
        provider: Optional provider for proposing findings. Defaults to
            ScriptedObserverProvider for deterministic testing.
    """
    graph = build_observer_graph()

    initial_state: ObserverState = {
        "run_id": run_id,
        "decision_records": decision_records,
        "events": [],
        "findings": [],
        "evidence_checks": [],
        "report": None,
        "provider": provider,
    }

    result = graph.invoke(initial_state)
    return result["report"]
