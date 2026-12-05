
from typing import Literal
from pydantic import BaseModel, Field, model_validator


class SeverityInput(BaseModel):
    incident_description: str = Field(min_length=20)
    affected_users: int = Field(ge=0)
    service_criticality: Literal["low", "medium", "high", "critical"]


class SeverityOutput(BaseModel):
    severity: Literal["P1", "P2", "P3", "P4"]
    category: Literal[
        "availability",
        "performance",
        "security",
        "data_loss",
        "other"
    ]
    escalation_required: bool
    justification: str = Field(min_length=20)

    @model_validator(mode="after")
    def validate_escalation(self):
        if self.severity in ["P1", "P2"] and not self.escalation_required:
            raise ValueError(
                "P1 and P2 incidents must require escalation."
            )
        return self
