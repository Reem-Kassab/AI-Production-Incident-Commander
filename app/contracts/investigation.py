
from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.contracts.incident import ServiceName


InvestigatorType = Literal["metrics", "logs"]

EvidenceSource = Literal["prometheus", "application_logs"]

InvestigationStatus = Literal[
    "completed",
    "partial",
    "failed",
]


class InvestigationTask(BaseModel):
    """
    A structured investigation request sent by the workflow
    controller to a specific investigator.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    task_id: str = Field(
        min_length=1,
        description="Unique identifier for this investigation task.",
    )

    incident_id: str = Field(
        min_length=1,
        description="ID of the incident being investigated.",
    )

    investigator: InvestigatorType = Field(
        description="Investigator responsible for this task.",
    )

    objective: str = Field(
        min_length=1,
        description="What this investigator should investigate.",
    )

    requested_checks: list[str] = Field(
        default_factory=list,
        description="Specific checks the investigator should perform.",
    )

    attempt: int = Field(
        default=1,
        ge=1,
        le=3,
        description="Investigation attempt number, bounded to 3.",
    )


class Evidence(BaseModel):
    """
    A traceable observation returned by an investigation tool.
    Evidence should represent observed data, not an agent's opinion.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    evidence_id: str = Field(
        min_length=1,
        description="Unique identifier for this evidence item.",
    )

    source: EvidenceSource = Field(
        description="System from which this evidence was retrieved.",
    )

    service: ServiceName = Field(
        description="Service associated with this evidence.",
    )

    tool_name: str = Field(
        min_length=1,
        description="Name of the tool that produced this evidence.",
    )

    observed_at: datetime = Field(
        description="Time when this evidence was observed.",
    )

    description: str = Field(
        min_length=1,
        description="Short factual description of the observation.",
    )

    details: dict[str, object] = Field(
        default_factory=dict,
        description="Structured raw or summarized observation data.",
    )

    query: str | None = Field(
        default=None,
        description="PromQL query or log filter used to retrieve the evidence.",
    )

    @field_validator("observed_at")
    @classmethod
    def validate_observed_at_timezone(
        cls,
        value: datetime,
    ) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "observed_at must include timezone information."
            )

        return value.astimezone(timezone.utc)


class InvestigationFinding(BaseModel):
    """
    The investigator's result, supported by traceable evidence.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    task_id: str = Field(
        min_length=1,
        description="ID of the investigation task that produced this finding.",
    )

    incident_id: str = Field(
        min_length=1,
        description="ID of the investigated incident.",
    )

    investigator: InvestigatorType = Field(
        description="Investigator that produced this finding.",
    )

    status: InvestigationStatus = Field(
        description="Whether the investigation completed successfully.",
    )

    summary: str = Field(
        min_length=1,
        description="Summary of the investigator's observations.",
    )

    evidence: list[Evidence] = Field(
        default_factory=list,
        description="Evidence supporting the investigation findings.",
    )

    limitations: list[str] = Field(
        default_factory=list,
        description="Missing data or limitations affecting the investigation.",
    )

    errors: list[str] = Field(
        default_factory=list,
        description="Errors encountered while performing the investigation.",
    )
