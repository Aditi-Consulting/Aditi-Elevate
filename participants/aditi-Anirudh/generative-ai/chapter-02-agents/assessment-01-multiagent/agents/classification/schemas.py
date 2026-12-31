
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class TicketCategory(str, Enum):
    HARDWARE = "hardware"
    SOFTWARE = "software"
    NETWORK = "network"
    ACCESS = "access_authentication"
    OTHER = "other"


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TicketInput(BaseModel):
    employee_id: str
    issue_description: str = Field(min_length=5)
    device_information: Optional[str] = None


class ClassificationResult(BaseModel):
    category: TicketCategory
    priority: TicketPriority

    classification_confidence: float = Field(ge=0, le=1)
    priority_confidence: float = Field(ge=0, le=1)

    needs_clarification: bool
    clarification_probability: float = Field(ge=0, le=1)
    clarification_question: Optional[str] = None

    category_probabilities: dict[str, float]
    priority_probabilities: dict[str, float]
