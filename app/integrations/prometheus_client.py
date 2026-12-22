
from typing import Any

import httpx


class PrometheusClientError(Exception):
    """Raised when communication with Prometheus fails."""


class PrometheusClient:
    def __init__(
        self,
        base_url: str = "http://localhost:9090",
        timeout: float = 10.0,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def query(self, promql: str) -> dict[str, Any]:
        """
        Execute an instant PromQL query against Prometheus.
        """

        if not promql.strip():
            raise ValueError("PromQL query cannot be empty.")

        url = f"{self.base_url}/api/v1/query"

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    url,
                    params={"query": promql},
                )

                response.raise_for_status()
                result = response.json()

        except httpx.TimeoutException as exc:
            raise PrometheusClientError(
                "Prometheus request timed out."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise PrometheusClientError(
                f"Prometheus returned HTTP {exc.response.status_code}."
            ) from exc

        except httpx.RequestError as exc:
            raise PrometheusClientError(
                f"Could not connect to Prometheus: {exc}"
            ) from exc

        except ValueError as exc:
            raise PrometheusClientError(
                "Prometheus returned an invalid JSON response."
            ) from exc

        if result.get("status") != "success":
            error_type = result.get("errorType", "unknown")
            error_message = result.get("error", "Unknown Prometheus error")

            raise PrometheusClientError(
                f"Prometheus query failed ({error_type}): {error_message}"
            )

        return result["data"]
