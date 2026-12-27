
"""Shared state for Employee IT Support workflow."""

from typing import Optional, TypedDict

from agents.investigation.schemas import InvestigationResult
from agents.resolution.schemas import ResolutionResult


class SupportState(TypedDict):

    # Employee ticket
    ticket_id: str
    title: str
    description: str

    # Classification output
    category: Optional[str]

    # Investigation output
    investigation: Optional[InvestigationResult]

    # Resolution output
    resolution: Optional[ResolutionResult]

    # Error information
    error: Optional[str]
