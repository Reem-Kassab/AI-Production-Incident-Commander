import asyncio
import time
from dataclasses import dataclass, field
from fastapi import HTTPException
from app.common.metrics import ACTIVE_FAILURE

@dataclass
class FailureState:
    mode: str | None = None
    delay_seconds: float = 0.0
    error_rate: float = 0.0
    timeout_seconds: float | None = None
    activated_at: float | None = None
    metadata: dict = field(default_factory=dict)

class FailureController:
    def __init__(self, service_name):
        self.service_name = service_name
        self.state = FailureState()

    def activate(self, mode, **kwargs):
        self.reset()
        self.state = FailureState(
            mode=mode,
            delay_seconds=kwargs.get("delay_seconds", 0),
            error_rate=kwargs.get("error_rate", 0),
            timeout_seconds=kwargs.get("timeout_seconds"),
            activated_at=time.time(),
            metadata=kwargs,
        )
        ACTIVE_FAILURE.labels(self.service_name, mode).set(1)
        return self.state

    def reset(self):
        if self.state.mode:
            ACTIVE_FAILURE.labels(self.service_name, self.state.mode).set(0)
        self.state = FailureState()

    async def before_request(self):
        if self.state.delay_seconds:
            await asyncio.sleep(self.state.delay_seconds)
        if self.state.error_rate >= 1:
            raise HTTPException(status_code=503, detail=f"Simulated failure: {self.state.mode}")
