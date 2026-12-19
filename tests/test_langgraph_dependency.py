"""Smallest reproducible test for the LangGraph dependency.

Per docs/research/COMPONENT-REUSE.md:18, every real dependency needs a
recorded license, version, pin and smallest reproducible test.

- Dependency: langgraph
- Version: 1.3.5
- License: MIT (Copyright (c) 2024 LangChain, Inc.)
- Purpose: read-only observer workflow (0.2.1), not the simulator engine.
"""

from langgraph.graph import StateGraph, END
from typing import TypedDict


class MinimalState(TypedDict):
    value: int


def increment(state: MinimalState) -> MinimalState:
    return {"value": state["value"] + 1}


def test_langgraph_minimal_workflow():
    """Verify LangGraph can build and run a minimal state graph."""
    graph = StateGraph(MinimalState)
    graph.add_node("increment", increment)
    graph.set_entry_point("increment")
    graph.add_edge("increment", END)
    compiled = graph.compile()

    result = compiled.invoke({"value": 0})
    assert result == {"value": 1}


def test_langgraph_version():
    """Verify the pinned version is installed."""
    import importlib.metadata

    version = importlib.metadata.version("langgraph")
    assert version == "1.3.5", f"Expected langgraph 1.3.5, got {version}"
