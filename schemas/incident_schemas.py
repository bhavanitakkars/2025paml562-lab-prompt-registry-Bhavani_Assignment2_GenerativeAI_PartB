
from typing import Optional, Literal
from pydantic import BaseModel, Field, model_validator


class IncidentInput(BaseModel):
    incident_report: str = Field(
        ...,
        min_length=20,
        description="Raw software incident report"
    )


class IncidentOutput(BaseModel):
    incident_id: Optional[str] = None
    title: Optional[str] = None
    affected_service: Optional[str] = None
    description: str = Field(
        ...,
        min_length=10,
        description="Description of the incident"
    )
    reported_timestamp: Optional[str] = None
    business_impact: Optional[str] = None
    affected_users: Optional[int] = Field(
        default=None,
        ge=0
    )
    status: Optional[
        Literal["open", "investigating", "resolved", "closed", "unknown"]
    ] = "unknown"

    @model_validator(mode="after")
    def validate_business_impact(self):
        if self.affected_users is not None and self.affected_users > 0:
            if not self.business_impact:
                raise ValueError(
                    "Business impact must be provided when users are affected."
                )
        return self
