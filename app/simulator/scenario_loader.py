import json
from pathlib import Path

SCENARIO_DIR = Path(__file__).resolve().parents[2] / "data" / "scenarios"

def load_scenarios():
    scenarios = {}
    for path in sorted(SCENARIO_DIR.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        scenarios[payload["scenario_id"]] = payload
    return scenarios

def get_scenario(scenario_id):
    scenarios = load_scenarios()
    if scenario_id not in scenarios:
        raise KeyError(f"Unknown scenario '{scenario_id}'. Available: {', '.join(scenarios)}")
    return scenarios[scenario_id]
