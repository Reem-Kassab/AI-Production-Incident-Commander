from app.simulator.scenario_loader import get_scenario, load_scenarios

def test_scenarios_are_discoverable():
    scenarios = load_scenarios()
    assert "payment_latency" in scenarios
    assert "payment_errors" in scenarios

def test_payment_latency_contract():
    scenario = get_scenario("payment_latency")
    assert scenario["target_service"] == "payments"
    assert scenario["injection"]["delay_seconds"] > 0
    assert scenario["trigger_request"]["path"] == "/orders"
