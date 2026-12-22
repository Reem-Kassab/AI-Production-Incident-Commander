from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.common.failures import FailureController
from app.common.schemas import FailureInjectionRequest
from app.common.service_factory import create_service_app
from app.common.logging_config import get_logger

SERVICE = "inventory"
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

class ReservationRequest(BaseModel):
    sku: str
    quantity: int = Field(gt=0)

@app.post("/inventory/reservations")
async def reserve_inventory(request: ReservationRequest):
    await failures.before_request()
    if request.sku not in {"LAPTOP-001", "PHONE-001", "MONITOR-001"}:
        raise HTTPException(status_code=404, detail="SKU not found")
    logger.info("Inventory reserved", extra={"service": SERVICE, "event": "inventory_reserved", "sku": request.sku})
    return {"sku": request.sku, "quantity": request.quantity, "status": "reserved"}
