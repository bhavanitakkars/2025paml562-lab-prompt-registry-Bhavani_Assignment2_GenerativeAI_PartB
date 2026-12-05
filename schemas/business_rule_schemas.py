
from typing import Literal
from pydantic import BaseModel, Field, model_validator


class BusinessRuleInput(BaseModel):
    incident_id: str = Field(min_length=3)
    severity: Literal["P1", "P2", "P3", "P4"]
    affected_users: int = Field(ge=0)
    assigned_team: Literal[
        "SRE", "Security", "Database", "Application", "ServiceDesk"
    ]
    category: Literal[
        "availability", "performance", "security",
        "data_loss", "other"
    ]
    escalation_required: bool


class BusinessRuleOutput(BaseModel):
    compliant: bool
    violations: list[str] = Field(default_factory=list)
    recommended_team: Literal[
        "SRE", "Security", "Database", "Application", "ServiceDesk"
    ]
    action_required: str = Field(min_length=10)

    @model_validator(mode="after")
    def validate_compliance(self):
        if self.compliant and self.violations:
            raise ValueError(
                "A compliant incident cannot contain violations."
            )

        if not self.compliant and not self.violations:
            raise ValueError(
                "A non-compliant incident must list violations."
            )

        return self
