"""Read-only observer for committed event records.

The observer validates findings against deterministic evidence and never
mutates the world or enters inhabitant prompts.
"""

from terrarium.observer.workflow import run_observer, build_observer_graph
from terrarium.observer.findings import Finding, EvidenceCheck, ObserverReport
from terrarium.observer.events import extract_events, extract_transfers, extract_claims
from terrarium.observer.evidence import check_finding, check_all_findings
from terrarium.observer.baseline import deterministic_summary, baseline_findings
from terrarium.observer.eval_set import (
    EvalCase,
    EVAL_CASES,
    get_eval_case,
    get_all_eval_cases,
)
from terrarium.observer.eval_runner import run_full_evaluation, compare_to_baseline
from terrarium.observer.provider import (
    ObserverProvider,
    ScriptedObserverProvider,
    OpenRouterObserverProvider,
    ObserverFindingProposal,
    ObserverResponse,
)

__all__ = [
    "run_observer",
    "build_observer_graph",
    "Finding",
    "EvidenceCheck",
    "ObserverReport",
    "extract_events",
    "extract_transfers",
    "extract_claims",
    "check_finding",
    "check_all_findings",
    "deterministic_summary",
    "baseline_findings",
    "EvalCase",
    "EVAL_CASES",
    "get_eval_case",
    "get_all_eval_cases",
    "run_full_evaluation",
    "compare_to_baseline",
    "ObserverProvider",
    "ScriptedObserverProvider",
    "OpenRouterObserverProvider",
    "ObserverFindingProposal",
    "ObserverResponse",
]
