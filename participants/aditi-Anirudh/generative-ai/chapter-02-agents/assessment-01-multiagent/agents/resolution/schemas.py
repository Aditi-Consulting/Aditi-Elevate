
from pydantic import BaseModel, Field
from typing import List, Optional


class ResolutionResult(BaseModel):
    ticket_id: str

    status: str

    employee_message: str

    recommended_actions: List[str] = Field(
        default_factory=list
    )

    escalation_reason: Optional[str] = None

    requires_human_support: bool = False
