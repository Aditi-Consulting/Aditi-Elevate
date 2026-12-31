
"""Employee IT Support Resolution Agent."""

import os

from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

from agents.investigation.schemas import InvestigationResult
from agents.resolution.schemas import ResolutionResult


load_dotenv()


RESOLUTION_PROMPT = """
You are an Employee IT Support Resolution Agent.

Your responsibility is to convert investigation findings
into clear and useful responses for employees.

You receive an investigation report containing:
- Ticket ID
- Category
- Investigation summary
- Possible root causes
- Evidence
- Troubleshooting steps
- Proposed solution
- Confidence
- Human support requirement

Your responsibilities:

1. Understand the investigation findings.
2. Explain the issue in simple language.
3. Provide safe and practical recommended actions.
4. Use only information supported by the investigation.
5. Escalate when human support is required.

Rules:

- Never invent evidence or technical findings.
- Do not claim that an issue has been fixed.
- Do not recommend destructive operations.
- Do not expose sensitive technical information.
- If evidence is insufficient, recommend human support.
- Keep the employee message concise and professional.

Return a structured resolution report.
"""


class ResolutionAgent:

    def __init__(self):

        self.llm = ChatOllama(
            model=os.getenv(
                "INVESTIGATION_MODEL",
                "qwen2.5-coder:1.5b"
            ),
            base_url=os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434"
            ),
            temperature=0
        )

        self.report_llm = self.llm.with_structured_output(
            ResolutionResult
        )

    def resolve_issue(
        self,
        investigation: InvestigationResult
    ) -> ResolutionResult:

        # Escalate immediately if the investigation
        # requires human support.
        if investigation.requires_human_support:

            return ResolutionResult(
                ticket_id=investigation.ticket_id,
                status="escalated",
                employee_message=(
                    "Your issue requires further investigation "
                    "by the IT support team. Your ticket has "
                    "been marked for human support."
                ),
                recommended_actions=[],
                escalation_reason=(
                    "The Investigation Agent determined that "
                    "human support is required."
                ),
                requires_human_support=True
            )

        investigation_data = investigation.model_dump_json(
            indent=2
        )

        resolution = self.report_llm.invoke(
            [
                SystemMessage(
                    content=RESOLUTION_PROMPT
                ),
                HumanMessage(
                    content=f"""
                    Investigation Report:

                    {investigation_data}

                    Prepare the employee-facing resolution.
                    """
                )
            ]
        )

        # Ensure the generated report retains the original
        # ticket identity and a valid escalation status.
        resolution.ticket_id = investigation.ticket_id

        return resolution
