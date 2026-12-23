
import asyncio
from datetime import datetime, timezone
from unittest.mock import AsyncMock

import pytest

import app.agents.metrics_investigator as metrics_module
from app.contracts.incident import IncidentContext
from app.contracts.investigation import InvestigationTask
from app.agents.metrics_investigator import MetricsInvestigator


@pytest.fixture
def incident():
    return IncidentContext(
        incident_id="INC-001",
        alert_name="HighErrorRate",
        affected_service="orders",
        severity="critical",
        description="Orders service has a high HTTP error rate.",
        started_at=datetime.now(timezone.utc),
    )


@pytest.fixture
def task(incident):
    return InvestigationTask(
        task_id="TASK-001",
        incident_id=incident.incident_id,
        investigator="metrics",
        objective="Investigate the health of the orders service.",
        requested_checks=["service_health", "request_rate"],
    )


@pytest.fixture
def investigator():
    return MetricsInvestigator()


def run_async(coroutine):
    """Run an async test operation without requiring pytest-asyncio."""
    return asyncio.run(coroutine)


def mock_prometheus_result(result_count=1):
    return {
        "status": "success",
        "query": "sample_promql_query",
        "result_type": "vector",
        "results": [{"value": [1234567890, "1"]}],
        "result_count": result_count,
    }


def test_investigate_returns_completed_finding(
    monkeypatch,
    incident,
    task,
    investigator,
):
    mock_health = AsyncMock(
        return_value={
            "status": "success",
            "service": "orders",
            "healthy": True,
            "message": "Service is healthy.",
        }
    )

    mock_query = AsyncMock(
        return_value=mock_prometheus_result()
    )

    monkeypatch.setattr(
        metrics_module,
        "get_service_health",
        mock_health,
    )
    monkeypatch.setattr(
        metrics_module,
        "query_prometheus",
        mock_query,
    )

    finding = run_async(
        investigator.investigate(incident, task)
    )

    assert finding.status == "completed"
    assert finding.incident_id == incident.incident_id
    assert finding.task_id == task.task_id
    assert finding.investigator == "metrics"

    assert len(finding.evidence) == 2
    assert finding.errors == []

    mock_health.assert_awaited_once_with("orders")
    mock_query.assert_awaited_once()


def test_investigate_creates_traceable_evidence(
    monkeypatch,
    incident,
    task,
    investigator,
):
    monkeypatch.setattr(
        metrics_module,
        "get_service_health",
        AsyncMock(return_value={"healthy": True}),
    )
    monkeypatch.setattr(
        metrics_module,
        "query_prometheus",
        AsyncMock(return_value=mock_prometheus_result()),
    )

    finding = run_async(
        investigator.investigate(incident, task)
    )

    for evidence in finding.evidence:
        assert evidence.evidence_id
        assert evidence.source == "prometheus"
        assert evidence.service == "orders"
        assert evidence.tool_name in {
            "get_service_health",
            "query_prometheus",
        }
        assert evidence.observed_at.tzinfo is not None
        assert evidence.description
        assert evidence.details


def test_investigate_returns_partial_when_one_check_fails(
    monkeypatch,
    incident,
    task,
    investigator,
):
    mock_health = AsyncMock(
        return_value={"healthy": True}
    )

    mock_query = AsyncMock(
        side_effect=RuntimeError("Prometheus is unavailable.")
    )

    monkeypatch.setattr(
        metrics_module,
        "get_service_health",
        mock_health,
    )
    monkeypatch.setattr(
        metrics_module,
        "query_prometheus",
        mock_query,
    )

    finding = run_async(
        investigator.investigate(incident, task)
    )

    assert finding.status == "partial"
    assert len(finding.evidence) == 1
    assert len(finding.errors) == 1
    assert "request_rate" in finding.errors[0]
    assert "Prometheus is unavailable." in finding.errors[0]


def test_investigate_returns_failed_when_all_checks_fail(
    monkeypatch,
    incident,
    task,
    investigator,
):
    monkeypatch.setattr(
        metrics_module,
        "get_service_health",
        AsyncMock(side_effect=RuntimeError("Health check failed.")),
    )
    monkeypatch.setattr(
        metrics_module,
        "query_prometheus",
        AsyncMock(side_effect=RuntimeError("Query failed.")),
    )

    finding = run_async(
        investigator.investigate(incident, task)
    )

    assert finding.status == "failed"
    assert finding.evidence == []
    assert len(finding.errors) == 2


def test_investigate_adds_limitation_when_no_samples_returned(
    monkeypatch,
    incident,
    investigator,
):
    task = InvestigationTask(
        task_id="TASK-002",
        incident_id=incident.incident_id,
        investigator="metrics",
        objective="Check request rate.",
        requested_checks=["request_rate"],
    )

    monkeypatch.setattr(
        metrics_module,
        "query_prometheus",
        AsyncMock(
            return_value=mock_prometheus_result(result_count=0)
        ),
    )

    finding = run_async(
        investigator.investigate(incident, task)
    )

    assert finding.status == "completed"
    assert len(finding.evidence) == 1
    assert any(
        "No Prometheus samples" in limitation
        for limitation in finding.limitations
    )


def test_investigate_rejects_mismatched_incident_id(
    incident,
    task,
    investigator,
):
    task.incident_id = "INC-DIFFERENT"

    with pytest.raises(
        ValueError,
        match="IDs do not match",
    ):
        run_async(
            investigator.investigate(incident, task)
        )


def test_investigate_rejects_non_metrics_task(
    incident,
    investigator,
):
    task = InvestigationTask(
        task_id="TASK-003",
        incident_id=incident.incident_id,
        investigator="logs",
        objective="Investigate application logs.",
    )

    with pytest.raises(
        ValueError,
        match="only accepts metrics tasks",
    ):
        run_async(
            investigator.investigate(incident, task)
        )


def test_investigate_reports_unsupported_checks(
    incident,
    investigator,
):
    task = InvestigationTask(
        task_id="TASK-004",
        incident_id=incident.incident_id,
        investigator="metrics",
        objective="Run an unsupported check.",
        requested_checks=["unknown_metric"],
    )

    finding = run_async(
        investigator.investigate(incident, task)
    )

    assert finding.status == "failed"
    assert finding.evidence == []
    assert any(
        "Unsupported checks" in error
        for error in finding.errors
    )
