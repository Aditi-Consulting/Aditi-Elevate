
from unittest.mock import MagicMock

from agents.resolution.agent import ResolutionAgent
from agents.investigation.schemas import InvestigationResult
from agents.resolution.schemas import ResolutionResult


def create_investigation_report(requires_human_support=False):

    return InvestigationResult(
        ticket_id="IT-001",
        category="backend",
        investigation_summary="Database connection failure.",
        possible_root_causes=[
            "Database service may be unavailable."
        ],
        evidence=[
            "Database connection failed in application logs."
        ],
        troubleshooting_steps=[
            "Check database service availability."
        ],
        proposed_solution="Verify database connectivity.",
        confidence=0.8,
        requires_human_support=requires_human_support
    )


def test_resolution_success():

    agent = ResolutionAgent()

    expected_result = ResolutionResult(
        ticket_id="IT-001",
        status="resolved_guidance",
        employee_message=(
            "The backend application is experiencing "
            "a database connectivity issue."
        ),
        recommended_actions=[
            "Contact IT support to verify database availability."
        ],
        escalation_reason=None,
        requires_human_support=False
    )

    # Mock the LLM to avoid calling Ollama.
    agent.report_llm = MagicMock()
    agent.report_llm.invoke.return_value = expected_result

    investigation = create_investigation_report(
        requires_human_support=False
    )

    result = agent.resolve_issue(investigation)

    assert isinstance(result, ResolutionResult)
    assert result.ticket_id == "IT-001"
    assert result.requires_human_support is False
    assert result.status == "resolved_guidance"

    agent.report_llm.invoke.assert_called_once()



def test_resolution_escalation():

    agent = ResolutionAgent()

    # Mock the LLM so we can verify whether it gets called.
    agent.report_llm = MagicMock()

    investigation = create_investigation_report(
        requires_human_support=True
    )

    result = agent.resolve_issue(investigation)

    assert isinstance(result, ResolutionResult)
    assert result.ticket_id == "IT-001"
    assert result.status == "escalated"
    assert result.requires_human_support is True
    assert result.escalation_reason is not None

    # LLM should not be called for immediate escalation.
    agent.report_llm.invoke.assert_not_called()

