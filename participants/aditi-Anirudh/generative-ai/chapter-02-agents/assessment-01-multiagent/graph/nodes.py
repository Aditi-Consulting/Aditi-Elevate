
"""LangGraph nodes for Employee IT Support."""

from agents.classification.agent import TicketRouter

from agents.investigation.agent import InvestigationAgent
from agents.investigation.schemas import InvestigationInput

from agents.resolution.agent import ResolutionAgent
from agents.resolution.schemas import ResolutionResult

from graph.state import SupportState


# Initialise agents once and reuse them.
ticket_router = TicketRouter()
investigation_agent = InvestigationAgent()
resolution_agent = ResolutionAgent()


def classification_node(state: SupportState) -> dict:
    """Classify the employee support ticket."""

    try:
        category = ticket_router.route(
            title=state["title"],
            description=state["description"]
        )

        print(f"\n[Classification] Category: {category}")

        return {
            "category": category,
            "error": None
        }

    except Exception as error:

        print(f"\n[Classification Error] {error}")

        return {
            "error": f"Classification failed: {error}"
        }


def investigation_node(state: SupportState) -> dict:
    """Investigate the classified ticket."""

    try:
        if not state.get("category"):
            raise ValueError("Ticket category is missing.")

        ticket = InvestigationInput(
            ticket_id=state["ticket_id"],
            title=state["title"],
            description=state["description"],
            category=state["category"]
        )

        investigation = investigation_agent.investigate_issue(
            ticket
        )

        print("\n[Investigation] Investigation completed.")

        return {
            "investigation": investigation,
            "error": None
        }

    except Exception as error:

        print(f"\n[Investigation Error] {error}")

        return {
            "error": f"Investigation failed: {error}"
        }


def resolution_node(state: SupportState) -> dict:
    """Generate the employee-facing resolution."""

    try:
        investigation = state.get("investigation")

        if investigation is None:
            raise ValueError("Investigation report is missing.")

        resolution = resolution_agent.resolve_issue(
            investigation
        )

        print(f"\n[Resolution] Status: {resolution.status}")

        return {
            "resolution": resolution,
            "error": None
        }

    except Exception as error:

        print(f"\n[Resolution Error] {error}")

        return {
            "error": f"Resolution failed: {error}"
        }


def error_node(state: SupportState) -> dict:
    """Handle failures and prepare human-support escalation."""

    error_message = state.get("error") or (
        "An unexpected workflow error occurred."
    )

    print(f"\n[Error Handler] {error_message}")

    resolution = ResolutionResult(
        ticket_id=state["ticket_id"],
        status="escalated",
        employee_message=(
            "We could not complete the automated processing "
            "of your ticket. Your issue requires review "
            "by the human IT support team."
        ),
        recommended_actions=[],
        escalation_reason=(
            "Automated workflow failure. "
            "Please refer to the internal error log."
        ),
        requires_human_support=True
    )

    return {
        "resolution": resolution
    }
