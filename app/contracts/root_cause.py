
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from app.contracts.incident import ServiceName


JudgeVerdict = Literal[
    "accepted",
    "needs_more_investigation",
    "inconclusive",
]


class RootCauseHypothesis(BaseModel):
    """
    One possible explanation for the incident,
    supported or contradicted by investigation evidence.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    hypothesis_id: str = Field(
        min_length=1,
        description="Unique identifier for this hypothesis.",
    )

    title: str = Field(
        min_length=1,
        description="Short title describing the suspected root cause.",
    )

    explanation: str = Field(
        min_length=1,
        description="Detailed explanation of the suspected root cause.",
    )

    affected_services: list[ServiceName] = Field(
        default_factory=list,
        description="Services potentially affected by this root cause.",
    )

    supporting_evidence_ids: list[str] = Field(
        default_factory=list,
        description="Evidence IDs supporting this hypothesis.",
    )

    contradicting_evidence_ids: list[str] = Field(
        default_factory=list,
        description="Evidence IDs contradicting this hypothesis.",
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description=(
            "Estimated confidence in this hypothesis. "
            "This is not a calibrated probability."
        ),
    )

    @model_validator(mode="after")
    def validate_evidence_references(self):
        supporting = set(self.supporting_evidence_ids)
        contradicting = set(self.contradicting_evidence_ids)

        if supporting & contradicting:
            raise ValueError(
                "An evidence item cannot both support "
                "and contradict the same hypothesis."
            )

        return self


class RootCauseAnalysis(BaseModel):
    """
    Complete root cause analysis produced by the Root Cause Analyst.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    analysis_id: str = Field(
        min_length=1,
        description="Unique identifier for this root cause analysis.",
    )

    incident_id: str = Field(
        min_length=1,
        description="Incident being analyzed.",
    )

    investigation_finding_ids: list[str] = Field(
        min_length=1,
        description="Finding IDs used to produce this analysis.",
    )

    hypotheses: list[RootCauseHypothesis] = Field(
        min_length=1,
        description="Possible root cause explanations.",
    )

    primary_hypothesis_id: str | None = Field(
        default=None,
        description="ID of the currently most likely hypothesis.",
    )

    overall_summary: str = Field(
        min_length=1,
        description="Summary of the root cause analysis.",
    )

    limitations: list[str] = Field(
        default_factory=list,
        description="Missing evidence or uncertainties affecting the analysis.",
    )

    @model_validator(mode="after")
    def validate_primary_hypothesis(self):
        hypothesis_ids = {
            hypothesis.hypothesis_id
            for hypothesis in self.hypotheses
        }

        if len(hypothesis_ids) != len(self.hypotheses):
            raise ValueError(
                "Hypothesis IDs must be unique within an analysis."
            )

        if (
            self.primary_hypothesis_id is not None
            and self.primary_hypothesis_id not in hypothesis_ids
        ):
            raise ValueError(
                "primary_hypothesis_id must reference "
                "a hypothesis in this analysis."
            )

        return self


class JudgeDecision(BaseModel):
    """
    Review decision produced by the Judge after evaluating
    a RootCauseAnalysis.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    incident_id: str = Field(
        min_length=1,
        description="Incident being reviewed.",
    )

    analysis_id: str = Field(
        min_length=1,
        description="Root cause analysis being reviewed.",
    )

    verdict: JudgeVerdict = Field(
        description="Final review decision.",
    )

    accepted_hypothesis_id: str | None = Field(
        default=None,
        description="Hypothesis accepted by the Judge, if any.",
    )

    rationale: str = Field(
        min_length=1,
        description="Explanation supporting the Judge's decision.",
    )

    concerns: list[str] = Field(
        default_factory=list,
        description="Contradictions, unsupported claims, or evidence gaps.",
    )

    requested_checks: list[str] = Field(
        default_factory=list,
        description="Additional checks requested before another review.",
    )

    @model_validator(mode="after")
    def validate_decision_requirements(self):
        if self.verdict == "accepted":
            if self.accepted_hypothesis_id is None:
                raise ValueError(
                    "An accepted decision must identify "
                    "the accepted hypothesis."
                )

            if self.requested_checks:
                raise ValueError(
                    "An accepted decision cannot request "
                    "additional investigation checks."
                )

        elif self.verdict == "needs_more_investigation":
            if not self.requested_checks:
                raise ValueError(
                    "A decision requesting more investigation "
                    "must specify requested checks."
                )

            if self.accepted_hypothesis_id is not None:
                raise ValueError(
                    "A hypothesis cannot be accepted while "
                    "requesting more investigation."
                )

        elif self.verdict == "inconclusive":
            if self.accepted_hypothesis_id is not None:
                raise ValueError(
                    "An inconclusive decision cannot accept "
                    "a hypothesis."
                )

        return self
