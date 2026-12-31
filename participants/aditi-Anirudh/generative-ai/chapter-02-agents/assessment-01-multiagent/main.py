
"""Employee IT Support Assistant - Application Entry Point."""

from graph.workflow import support_workflow


def main():

    print("\n===== EMPLOYEE IT SUPPORT ASSISTANT =====")

    ticket_id = input("Enter ticket ID: ").strip()
    title = input("Enter ticket title: ").strip()
    description = input("Describe your issue: ").strip()

    if not ticket_id or not title or not description:
        print("Error: All ticket fields are required.")
        return

    # Initial shared state.
    initial_state = {
        "ticket_id": ticket_id,
        "title": title,
        "description": description,
        "category": None,
        "investigation": None,
        "resolution": None,
        "error": None,
    }

    try:
        print("\nProcessing your IT support ticket...")

        # Execute the complete LangGraph workflow.
        result = support_workflow.invoke(initial_state)

        print("\n========== FINAL RESULT ==========")

        print(f"Ticket ID: {result['ticket_id']}")
        print(f"Category: {result['category']}")

        resolution = result["resolution"]

        print(f"Status: {resolution.status}")

        print("\nEmployee Message:")
        print(resolution.employee_message)

        print("\nRecommended Actions:")

        for action in resolution.recommended_actions:
            print(f"- {action}")

        if resolution.requires_human_support:
            print("\nEscalation Reason:")
            print(resolution.escalation_reason)

        print("\n==================================")

    except Exception as error:
        print(f"\nWorkflow failed: {error}")
        print("The ticket requires further review by IT support.")


if __name__ == "__main__":
    main()
