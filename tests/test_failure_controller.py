import pytest
from app.common.failures import FailureController

@pytest.mark.asyncio
async def test_failure_controller_latency_state():
    controller = FailureController("payments")
    state = controller.activate("latency", delay_seconds=2, error_rate=0)
    assert state.mode == "latency"
    assert state.delay_seconds == 2
    controller.reset()
    assert controller.state.mode is None
