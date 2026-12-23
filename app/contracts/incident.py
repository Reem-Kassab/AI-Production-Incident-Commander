
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


ServiceName = Literal["orders", "payments", "inventory"]

IncidentSeverity = Literal[
    "critical",
    "high",
    "warning",
    "info",
]


class IncidentContext(BaseModel):
    """
    Normalized incident information shared across the workflow.

    This model is independent of the original alert provider payload.
    The Incident API will normalize incoming alerts into this contract.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    incident_id: str = Field(
        min_length=1,
        description="Unique identifier assigned to the incident.",
    )

    alert_name: str = Field(
        min_length=1,
        description="Name of the alert that triggered the incident.",
    )

    affected_service: ServiceName = Field(
        description="Primary service affected by the incident.",
    )

    severity: IncidentSeverity

    description: str = Field(
        min_length=1,
        description="Human-readable description of the incident.",
    )

    started_at: datetime = Field(
        description="Timestamp when the alert started.",
    )

    labels: dict[str, str] = Field(
        default_factory=dict,
        description="Alert labels supplied by the monitoring system.",
    )

    annotations: dict[str, str] = Field(
        default_factory=dict,
        description="Additional alert information and descriptions.",
    )

    @field_validator("started_at")
    @classmethod
    def validate_started_at_timezone(
        cls,
        value: datetime,
    ) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "started_at must include timezone information."
            )

        return value.astimezone(timezone.utc)
