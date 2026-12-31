
"""Employee IT support ticket classification using Laya."""

from functools import lru_cache
from laya import Router


DEFAULT_REVIEW_THRESHOLD = 0.70

CATEGORIES = {
    "backend": """
        Handles server-side application problems, APIs, business logic,
        authentication, authorisation, databases and data processing.

        Common issues:
        - HTTP 500, 502, 503 originating from application services.
        - API failures and incorrect responses.
        - Backend exceptions and application crashes.
        - Database connection failures and slow queries.
        - Authentication and authorisation failures.

        Classification guidance:
        Choose backend when the primary issue is server-side code,
        APIs, business logic or database operations.
    """,

    "frontend": """
        Handles user-facing application problems, browser behaviour,
        React components, UI rendering and client-side interactions.

        Common issues:
        - React component crashes and blank screens.
        - JavaScript errors.
        - Incorrect layouts and styling.
        - Broken buttons, forms and navigation.
        - Client-side state management problems.
        - Browser-side API integration problems.

        Classification guidance:
        Choose frontend when the primary issue is in the browser,
        UI, client-side code or user interaction.
    """,

    "infra": """
        Handles infrastructure, deployment, cloud resources,
        networking, containers and runtime configuration.

        Common issues:
        - Docker container failures.
        - Deployment and CI/CD failures.
        - AWS resource and IAM problems.
        - DNS, load balancer and gateway failures.
        - Environment variable and configuration errors.
        - CPU, memory and disk exhaustion.
        - Firewall, ports and connectivity issues.

        Classification guidance:
        Choose infra when the issue relates to deployment,
        networking, cloud resources, containers or runtime environment.
    """
}


class TicketRouter:

    def __init__(self):
        self._router = None

    def _get_model(self):

        if self._router is None:
            self._router = Router(preload=True)

        return self._router

    def route(self, title: str, description: str) -> str:

        if not title.strip() or not description.strip():
            raise ValueError(
                "Ticket title and description are required."
            )

        body = (
            f"Title: {title}\n"
            f"Description: {description}"
        )

        questions = {
            "department": {
                "type": "choice",

                "instructions": (
                    "Classify the support ticket into exactly one "
                    "category: backend, frontend, or infra. "
                    "Choose backend for API, server, application "
                    "logic or database issues. "
                    "Choose frontend for UI, React or browser-side "
                    "issues. "
                    "Choose infra for deployment, Docker, cloud "
                    "or networking issues."
                ),

                "criteria": CATEGORIES,
            }
        }

        result = self._get_model().predict(
            {"body": body},
            questions
        )

        if isinstance(result, dict):

            answers = result.get("answers", result)

            if not isinstance(answers, dict):
                answers = {}

            answer = answers.get(
                "department",
                answers.get("category", {})
            )

            if isinstance(answer, dict):

                choice = next(
                    (
                        answer[key]
                        for key in (
                            "choice",
                            "value",
                            "selected",
                            "answer",
                            "label"
                        )
                        if isinstance(answer.get(key), str)
                    ),
                    None
                )

            elif isinstance(answer, str):
                choice = answer

            else:
                choice = None

        else:
            choice = None

        category = (
            choice.strip().lower()
            if isinstance(choice, str)
            else ""
        )

        if category not in CATEGORIES:

            raise ValueError(
                f"Laya returned an invalid category: {category!r}. "
                f"Expected: {', '.join(CATEGORIES)}."
            )

        return category
