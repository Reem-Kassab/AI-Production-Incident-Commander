import httpx
from app.common.config import settings
from app.simulator.scenario_loader import get_scenario

SERVICE_URLS = {
    "orders": "http://localhost:8001",
    "payments": settings.payments_service_url.replace("payments", "localhost"),
    "inventory": settings.inventory_service_url.replace("inventory", "localhost"),
}

def run_scenario(scenario_id):
    scenario = get_scenario(scenario_id)
    target = scenario["target_service"]
    response = httpx.post(f"{SERVICE_URLS[target]}/admin/failures",
        json=scenario["injection"], timeout=10)
    response.raise_for_status()
    return {
        "scenario_id": scenario_id,
        "description": scenario["description"],
        "target_service": target,
        "injection_result": response.json(),
        "trigger_request": scenario.get("trigger_request"),
        "expected_root_cause": scenario.get("expected_root_cause"),
    }

def reset_service(service):
    if service not in SERVICE_URLS:
        raise ValueError(f"Unsupported service: {service}")
    response = httpx.delete(f"{SERVICE_URLS[service]}/admin/failures", timeout=10)
    response.raise_for_status()
    return response.json()
