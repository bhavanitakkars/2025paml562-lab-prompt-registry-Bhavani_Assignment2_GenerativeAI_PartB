
from typing import Literal
from pydantic import BaseModel, Field, model_validator


class RCAInput(BaseModel):
    incident_description: str = Field(min_length=20)
    severity: Literal["P1", "P2", "P3", "P4"]
    affected_service: str = Field(min_length=2)
    business_impact: str = Field(min_length=10)
    investigation_findings: str = Field(min_length=20)


class RCAOutput(BaseModel):
    incident_summary: str = Field(min_length=20)
    root_cause: str = Field(min_length=20)
    contributing_factors: list[str] = Field(min_length=1)
    corrective_actions: list[str] = Field(min_length=1)
    preventive_actions: list[str] = Field(min_length=1)
    priority: Literal["critical", "high", "medium", "low"]
    confidence: float = Field(ge=0.0, le=1.0)

    @model_validator(mode="after")
    def validate_actions(self):
        if not self.root_cause.strip():
            raise ValueError("Root cause cannot be empty.")

        if not self.corrective_actions:
            raise ValueError("At least one corrective action is required.")

        if not self.preventive_actions:
            raise ValueError("At least one preventive action is required.")

        return self
