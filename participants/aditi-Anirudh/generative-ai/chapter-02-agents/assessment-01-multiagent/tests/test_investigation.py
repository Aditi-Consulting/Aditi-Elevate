
from agents.investigation.agent import InvestigationAgent
from agents.investigation.schemas import InvestigationInput


def main():

    agent = InvestigationAgent()

    ticket = InvestigationInput(
        ticket_id="IT-1001",
        title="Backend API returning HTTP 500",
        description="""
        GET /api/users returns HTTP 500.

        Application logs:
        ERROR: Database connection failed.
        ERROR: Unable to retrieve user records.
        """,
        category="backend"
    )

    result = agent.investigate_issue(ticket)

    print("\n===== INVESTIGATION REPORT =====")

    print(result.model_dump_json(indent=4))


if __name__ == "__main__":
    main()
