
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from app.contracts.incident import ServiceName


RiskLevel = Literal[
    "low",
    "medium",
    "high",
    "critical",
]


class RemediationRecommendation(BaseModel):
    """
    One proposed remediation action for an accepted root cause.

    This model describes a recommendation only.
    It does not authorize or execute remediation.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    recommendation_id: str = Field(
        min_length=1,
        description="Unique identifier for this recommendation.",
    )

    action: str = Field(
        min_length=1,
        description="The remediation action being proposed.",
    )

    rationale: str = Field(
        min_length=1,
        description="Why this action is appropriate for the accepted root cause.",
    )

    target_services: list[ServiceName] = Field(
        min_length=1,
        description="Services affected by the proposed action.",
    )

    supporting_evidence_ids: list[str] = Field(
        default_factory=list,
        description="Evidence IDs supporting this recommendation.",
    )

    risk_level: RiskLevel = Field(
        description="Estimated risk of applying this recommendation.",
    )

    expected_impact: str = Field(
        min_length=1,
        description="Expected outcome if the recommendation is applied.",
    )

    preconditions: list[str] = Field(
        default_factory=list,
        description="Conditions that must be satisfied before execution.",
    )

    verification_steps: list[str] = Field(
        min_length=1,
        description="Checks required to verify the remediation outcome.",
    )

    rollback_plan: str = Field(
        min_length=1,
        description="How to reverse the action if it causes problems.",
    )

    approval_required: Literal[True] = Field(
        default=True,
        description="Human approval is mandatory in the first version.",
    )


class RecommendationReport(BaseModel):
    """
    Complete remediation recommendation report
    produced for an accepted root cause.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    report_id: str = Field(
        min_length=1,
        description="Unique identifier for this recommendation report.",
    )

    incident_id: str = Field(
        min_length=1,
        description="Incident associated with these recommendations.",
    )

    analysis_id: str = Field(
        min_length=1,
        description="Accepted root cause analysis used as the basis.",
    )

    accepted_hypothesis_id: str = Field(
        min_length=1,
        description="Root cause hypothesis accepted by the Judge.",
    )

    recommendations: list[RemediationRecommendation] = Field(
        min_length=1,
        description="Proposed remediation actions.",
    )

    overall_summary: str = Field(
        min_length=1,
        description="Summary of the proposed remediation strategy.",
    )

    @model_validator(mode="after")
    def validate_recommendation_ids(self):
        recommendation_ids = [
            recommendation.recommendation_id
            for recommendation in self.recommendations
        ]

        if len(recommendation_ids) != len(set(recommendation_ids)):
            raise ValueError(
                "Recommendation IDs must be unique within a report."
            )

        return self
