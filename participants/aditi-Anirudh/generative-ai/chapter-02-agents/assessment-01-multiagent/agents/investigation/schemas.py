
from typing import List, Optional
from pydantic import BaseModel, Field


class InvestigationInput(BaseModel):
    ticket_id: str
    title: str
    description: str
    category: str


class InvestigationResult(BaseModel):

    ticket_id: str

    category: str

    investigation_summary: str

    possible_root_causes: List[str] = Field(
        default_factory=list
    )

    evidence: List[str] = Field(
        default_factory=list
    )

    troubleshooting_steps: List[str] = Field(
        default_factory=list
    )

    proposed_solution: Optional[str] = None

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )

    requires_human_support: bool = False
