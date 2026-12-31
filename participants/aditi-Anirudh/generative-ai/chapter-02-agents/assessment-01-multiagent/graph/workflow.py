
"""LangGraph workflow for Employee IT Support."""

from langgraph.graph import StateGraph, START, END

from graph.state import SupportState

from graph.nodes import (
    classification_node,
    investigation_node,
    resolution_node,
    error_node,
)


def check_error(state: SupportState) -> str:
    """Determine whether the workflow should continue."""

    if state.get("error"):
        return "error"

    return "continue"


def build_workflow():
    """Build and compile the employee IT support workflow."""

    workflow = StateGraph(SupportState)

    # Register nodes.
    workflow.add_node(
        "classification",
        classification_node
    )

    workflow.add_node(
        "investigation",
        investigation_node
    )

    workflow.add_node(
        "resolution",
        resolution_node
    )

    workflow.add_node(
        "error",
        error_node
    )

    # Starting point.
    workflow.add_edge(
        START,
        "classification"
    )

    # Classification -> Investigation or Error.
    workflow.add_conditional_edges(
        "classification",
        check_error,
        {
            "continue": "investigation",
            "error": "error"
        }
    )

    # Investigation -> Resolution or Error.
    workflow.add_conditional_edges(
        "investigation",
        check_error,
        {
            "continue": "resolution",
            "error": "error"
        }
    )

    # Resolution -> End or Error.
    workflow.add_conditional_edges(
        "resolution",
        check_error,
        {
            "continue": END,
            "error": "error"
        }
    )

    # Error handling always terminates the workflow.
    workflow.add_edge(
        "error",
        END
    )

    return workflow.compile()


# Compiled workflow.
support_workflow = build_workflow()
