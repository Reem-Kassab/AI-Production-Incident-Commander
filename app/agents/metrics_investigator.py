
from datetime import datetime, timezone
from uuid import uuid4

from app.contracts.incident import IncidentContext
from app.contracts.investigation import (
    Evidence,
    InvestigationFinding,
    InvestigationTask,
)
from app.tools.prometheus_tools import (
    get_service_health,
    query_prometheus,
)


class MetricsInvestigator:
    """
    Investigates an incident using Prometheus metrics.

    Responsibilities:
    - Execute predefined metric checks.
    - Collect factual observations.
    - Convert observations into traceable Evidence.
    - Return an InvestigationFinding.

    This component does not determine the root cause.
    """

    CHECKS = {
        "service_health",
        "request_rate",
        "http_error_rate",
        "p95_latency",
        "dependency_errors",
        "active_failure",
    }

    def _build_queries(self, service: str) -> dict[str, str]:
        return {
            "request_rate": (
                f'sum(rate(http_requests_total{{service="{service}"}}[5m]))'
            ),
            "http_error_rate": (
                f'100 * '
                f'sum(rate(http_requests_total{{service="{service}",status=~"5.."}}[5m])) '
                f'/ clamp_min('
                f'sum(rate(http_requests_total{{service="{service}"}}[5m])), 1'
                f')'
            ),
            "p95_latency": (
                f'histogram_quantile(0.95, '
                f'sum by (le) (rate('
                f'http_request_duration_seconds_bucket{{service="{service}"}}[5m]'
                f')))'
            ),
            "dependency_errors": (
                f'sum by (dependency, error_type) '
                f'(rate(dependency_errors_total{{service="{service}"}}[5m]))'
            ),
            "active_failure": (
                f'injected_failure_active{{service="{service}"}}'
            ),
        }

    async def investigate(
        self,
        incident: IncidentContext,
        task: InvestigationTask,
    ) -> InvestigationFinding:

        if task.incident_id != incident.incident_id:
            raise ValueError(
                "Investigation task and incident IDs do not match."
            )

        if task.investigator != "metrics":
            raise ValueError(
                "MetricsInvestigator only accepts metrics tasks."
            )

        service = incident.affected_service

        requested_checks = task.requested_checks or list(self.CHECKS)

        unsupported_checks = [
            check
            for check in requested_checks
            if check not in self.CHECKS
        ]

        checks = [
            check
            for check in requested_checks
            if check in self.CHECKS
        ]

        evidence: list[Evidence] = []
        errors: list[str] = []
        limitations: list[str] = []

        if unsupported_checks:
            errors.append(
                f"Unsupported checks: {unsupported_checks}"
            )

        queries = self._build_queries(service)

        for check in checks:
            observed_at = datetime.now(timezone.utc)

            try:
                if check == "service_health":
                    result = await get_service_health(service)

                    query = f'up{{job="{service}"}}'

                else:
                    query = queries[check]
                    result = await query_prometheus(query)

                    if result["result_count"] == 0:
                        limitations.append(
                            f"No Prometheus samples returned for {check}."
                        )

                evidence.append(
                    Evidence(
                        evidence_id=f"evidence-{uuid4().hex}",
                        source="prometheus",
                        service=service,
                        tool_name=(
                            "get_service_health"
                            if check == "service_health"
                            else "query_prometheus"
                        ),
                        observed_at=observed_at,
                        description=(
                            f"Prometheus observation for "
                            f"{check} on {service}."
                        ),
                        details={
                            "check": check,
                            "result": result,
                        },
                        query=query,
                    )
                )

            except Exception as exc:
                errors.append(
                    f"Check '{check}' failed: {type(exc).__name__}: {exc}"
                )

        if not checks or not evidence:
            status = "failed"

        elif errors:
            status = "partial"

        else:
            status = "completed"

        summary = (
            f"Metrics investigation for {service}: "
            f"{len(evidence)} checks produced evidence, "
            f"{len(errors)} checks failed."
        )

        return InvestigationFinding(
            task_id=task.task_id,
            incident_id=incident.incident_id,
            investigator="metrics",
            status=status,
            summary=summary,
            evidence=evidence,
            limitations=limitations,
            errors=errors,
        )
