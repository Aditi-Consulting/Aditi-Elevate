
from agents.investigation.tools import (
    analyse_logs,
    check_service,
    search_knowledge_base
)


def main():

    print("\n--- LOG ANALYSIS ---")

    logs = """
    INFO: Application started
    ERROR: Database connection failed
    CRITICAL: Service unavailable
    INFO: Retry initiated
    """

    print(analyse_logs(logs))

    print("\n--- SERVICE CHECK ---")

    print(
        check_service(
            "backend-api",
            "healthy"
        )
    )

    print("\n--- KNOWLEDGE BASE SEARCH ---")

    results = search_knowledge_base(
        "backend database connection error"
    )

    for result in results:
        print(result)


if __name__ == "__main__":
    main()
