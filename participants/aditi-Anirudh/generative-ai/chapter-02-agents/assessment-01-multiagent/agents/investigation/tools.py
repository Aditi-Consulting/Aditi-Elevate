
import os
import re
from pathlib import Path
from urllib.parse import urlparse

import requests
from langchain_core.tools import tool
from dotenv import load_dotenv

load_dotenv()


# ==================================================
# TOOL 1: LOG ANALYSER
# ==================================================

@tool
def analyse_logs(log_text: str) -> dict:
    """
    Analyse application logs and identify errors,
    exceptions, failures and timeouts.

    Args:
        log_text: Application log content to analyse.
    """

    if not log_text or not log_text.strip():
        return {
            "status": "error",
            "message": "No log data provided."
        }

    error_keywords = [
        "ERROR",
        "CRITICAL",
        "EXCEPTION",
        "TRACEBACK",
        "FAILED",
        "TIMEOUT"
    ]

    detected_errors = []

    for line in log_text.splitlines():

        if any(
            keyword in line.upper()
            for keyword in error_keywords
        ):
            detected_errors.append(line.strip())

    return {
        "status": "success",
        "total_lines": len(log_text.splitlines()),
        "errors_found": len(detected_errors),
        "errors": detected_errors[:20]
    }


# ==================================================
# TOOL 2: API DIAGNOSTIC
# ==================================================

@tool
def check_api(url: str) -> dict:
    """
    Check an approved HTTP API endpoint.

    Only hosts specified in API_ALLOWED_HOSTS
    are permitted.

    Args:
        url: Approved API endpoint URL.
    """

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https"):
        raise ValueError(
            "Only HTTP and HTTPS URLs are allowed."
        )

    if not parsed_url.hostname:
        raise ValueError("Invalid API URL.")

    allowed_hosts = {
        host.strip().lower()
        for host in os.getenv(
            "API_ALLOWED_HOSTS", ""
        ).split(",")
        if host.strip()
    }

    if parsed_url.hostname.lower() not in allowed_hosts:
        raise ValueError(
            "API host is not in the approved allowlist."
        )

    try:

        response = requests.get(
            url,
            timeout=10,
            allow_redirects=False
        )

        return {
            "status": "success",
            "http_status": response.status_code,
            "response_time": response.elapsed.total_seconds(),
            "available": response.status_code < 500
        }

    except requests.RequestException as error:

        return {
            "status": "error",
            "message": str(error),
            "available": False
        }


# ==================================================
# TOOL 3: SERVICE HEALTH CHECK
# ==================================================

@tool
def check_service(
    service_name: str,
    reported_status: str
) -> dict:
    """
    Interpret service health information supplied by
    an authorised monitoring integration.

    This tool does not independently connect to services.

    Args:
        service_name: Name of the monitored service.
        reported_status: Status received from monitoring.
    """

    if not service_name.strip():
        raise ValueError("Service name is required.")

    valid_statuses = {
        "running",
        "healthy",
        "active",
        "stopped",
        "unhealthy",
        "failed",
        "unknown"
    }

    status = reported_status.strip().lower()

    if status not in valid_statuses:
        raise ValueError(
            f"Unsupported service status: {status}"
        )

    return {
        "service": service_name,
        "reported_status": status,
        "healthy": status in {
            "running",
            "healthy",
            "active"
        }
    }


# ==================================================
# TOOL 4: KNOWLEDGE BASE SEARCH
# ==================================================

@tool
def search_knowledge_base(query: str) -> list:
    """
    Search internal IT troubleshooting documentation.

    Searches Markdown and text files inside the
    knowledge_base directory.

    Args:
        query: Keywords describing the IT issue.
    """

    if not query or not query.strip():
        return []

    knowledge_path = Path("knowledge_base")

    if not knowledge_path.exists():
        return []

    keywords = set(
        re.findall(r"\w+", query.lower())
    )

    results = []

    for file_path in knowledge_path.rglob("*"):

        if file_path.suffix.lower() not in (
            ".md",
            ".txt"
        ):
            continue

        try:

            content = file_path.read_text(
                encoding="utf-8"
            )

        except (OSError, UnicodeDecodeError):
            continue

        content_lower = content.lower()

        matched_keywords = [
            word
            for word in keywords
            if word in content_lower
        ]

        if matched_keywords:

            results.append({
                "document": file_path.name,
                "matched_keywords": matched_keywords,
                "content": content[:2000]
            })

    return results[:5]
