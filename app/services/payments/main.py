from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.common.failures import FailureController
from app.common.schemas import FailureInjectionRequest
from app.common.service_factory import create_service_app
from app.common.logging_config import get_logger

SERVICE = "payments"
app = create_service_app(SERVICE)
logger = get_logger(SERVICE)
failures = FailureController(SERVICE)

@app.get("/health")
def health():
    return {"service": SERVICE, "status": "healthy", "failure_mode": failures.state.mode}

@app.get("/internal/failure-state")
def failure_state():
    return failures.state.__dict__

@app.post("/admin/failures")
def inject_failure(request: FailureInjectionRequest):
    state = failures.activate(request.mode, delay_seconds=request.delay_seconds,
        error_rate=request.error_rate, timeout_seconds=request.timeout_seconds)
    logger.warning("Failure injected", extra={"service": SERVICE, "event": "failure_injected", "failure_mode": state.mode})
    return {"status": "activated", "state": state.__dict__}

@app.delete("/admin/failures")
def reset_failure():
    failures.reset()
    logger.info("Failure reset", extra={"service": SERVICE, "event": "failure_reset"})
    return {"status": "reset"}

import random
import uuid

class PaymentRequest(BaseModel):
    order_id: str
    amount: float = Field(gt=0)

@app.post("/payments")
async def process_payment(request: PaymentRequest):
    await failures.before_request()
    if failures.state.error_rate > 0 and random.random() < failures.state.error_rate:
        raise HTTPException(status_code=503, detail="Simulated payment provider failure")
    payment_id = f"PAY-{uuid.uuid4().hex[:10].upper()}"
    logger.info("Payment processed", extra={"service": SERVICE, "event": "payment_processed", "order_id": request.order_id})
    return {"payment_id": payment_id, "order_id": request.order_id, "status": "approved", "amount": request.amount}
