
from typing import Any, Literal

from app.integrations.prometheus_client import (
    PrometheusClient,
    PrometheusClientError,
)


ServiceName = Literal["orders", "payments", "inventory"]


async def get_service_health(
    service: ServiceName,
) -> dict[str, Any]:
    """
    Check whether a microservice is up according to Prometheus.
    """

    if service not in ("orders", "payments", "inventory"):
        raise ValueError(f"Unsupported service: {service}")

    client = PrometheusClient()

    query = f'up{{job="{service}"}}'

    try:
        data = await client.query(query)

    except PrometheusClientError:
        raise

    results = data.get("result", [])

    if not results:
        return {
            "status": "unknown",
            "service": service,
            "healthy": None,
            "message": "No health metric found for this service.",
        }

    value = results[0]["value"][1]
    is_healthy = value == "1"

    return {
        "status": "success",
        "service": service,
        "healthy": is_healthy,
        "message": (
            "Service is healthy."
            if is_healthy
            else "Service is down or unreachable."
        ),
    }


async def query_prometheus(
    promql: str,
) -> dict[str, Any]:
    """
    Execute an agent-generated PromQL instant query.

    The agent decides what to investigate and generates
    the PromQL query based on the incident context.
    """

    if not isinstance(promql, str) or not promql.strip():
        raise ValueError("PromQL query cannot be empty.")

    if len(promql) > 2000:
        raise ValueError("PromQL query is too long.")

    normalized_query = promql.strip()

    # This tool is read-only. Reject Prometheus administrative
    # or other non-query API paths; the client only calls /api/v1/query.
    client = PrometheusClient()

    try:
        data = await client.query(normalized_query)

    except PrometheusClientError:
        raise

    return {
        "status": "success",
        "query": normalized_query,
        "result_type": data.get("resultType"),
        "results": data.get("result", []),
        "result_count": len(data.get("result", [])),
    }
