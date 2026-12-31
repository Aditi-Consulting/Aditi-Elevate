
"""Employee IT Support Investigation Agent."""

import os

from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent

from agents.investigation.schemas import (
    InvestigationInput,
    InvestigationResult,
)

from agents.investigation.tools import (
    analyse_logs,
    check_api,
    search_knowledge_base,
)


load_dotenv()


INVESTIGATION_PROMPT = """
You are an IT Support Investigation Agent.

Your responsibility is to investigate classified employee IT tickets.

You receive:
- Ticket ID
- Ticket title
- Ticket description
- Classification category

Supported categories:
- backend
- frontend
- infra

Your responsibilities:

1. Understand the reported technical issue.
2. Identify what evidence is available.
3. Select relevant diagnostic tools.
4. Analyse the results returned by those tools.
5. Identify possible root causes.
6. Recommend troubleshooting steps.
7. Prepare an investigation report.

Available tools:

- analyse_logs: Analyse log content supplied in the ticket.
- check_api: Check an API endpoint if its URL is supplied
  and the host is approved.
- search_knowledge_base: Search internal troubleshooting documents.

Rules:

- Only investigate the supplied ticket.
- Do not invent diagnostic evidence.
- Do not claim a tool was executed unless it returned a result.
- Do not invent API URLs or log content.
- If evidence is insufficient, explicitly mention it.
- Root causes must be labelled as possible unless confirmed by evidence.
- Never execute destructive operations.
- Do not claim that the issue has been resolved.
- Escalate issues that cannot be safely investigated.

Return a concise investigation report.
"""


class InvestigationAgent:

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

        self.tools = [
            analyse_logs,
            check_api,
            search_knowledge_base
        ]

        self.agent = create_react_agent(
            model=self.llm,
            tools=self.tools,
            prompt=INVESTIGATION_PROMPT
        )

        self.report_llm = self.llm.with_structured_output(
            InvestigationResult
        )

    def investigate_issue(
        self,
        ticket: InvestigationInput
    ) -> InvestigationResult:

        ticket_context = f"""
        Ticket ID: {ticket.ticket_id}

        Title: {ticket.title}

        Description:
        {ticket.description}

        Classification: {ticket.category}
        """

        # Stage 1: Investigate using available tools.
        investigation = self.agent.invoke(
            {
                "messages": [
                    HumanMessage(content=ticket_context)
                ]
            },
            config={
                "recursion_limit": 10
            }
        )

        messages = investigation["messages"]

        transcript = "\n\n".join(
            f"{message.type}: {message.content}"
            for message in messages
        )

        # Stage 2: Convert investigation findings
        # into the required Pydantic structure.
        report = self.report_llm.invoke(
            [
                SystemMessage(
                    content=(
                        "Create a structured investigation report "
                        "using only the supplied ticket and investigation "
                        "transcript. Do not invent evidence. "
                        "If no diagnostic evidence was collected, "
                        "state that clearly. Set requires_human_support "
                        "to true when the issue cannot be safely "
                        "investigated or evidence is insufficient."
                    )
                ),
                HumanMessage(
                    content=f"""
                    Original ticket:
                    {ticket_context}

                    Investigation transcript:
                    {transcript}

                    Create the investigation report.
                    """
                )
            ]
        )

        return report
