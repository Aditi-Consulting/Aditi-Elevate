
from agents.classification.agent import TicketRouter


def main():

    router = TicketRouter()

    title = "API returning internal server error"

    description = """
    The employee is unable to retrieve user information.
    The GET /api/users endpoint returns HTTP 500.
    The frontend is loading correctly, but the API fails.
    """

    category = router.route(
        title=title,
        description=description
    )

    print("\n===== LAYA CLASSIFICATION =====")

    print(f"Ticket: {title}")
    print(f"Category: {category}")


if __name__ == "__main__":
    main()
