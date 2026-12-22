from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.common.failures import FailureController
from app.common.schemas import FailureInjectionRequest
from app.common.service_factory import create_service_app
from app.common.logging_config import get_logger

SERVICE = "orders"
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

import uuid
import httpx
from app.common.config import settings
from app.common.schemas import OrderCreate
from app.common.metrics import DEPENDENCY_ERRORS

orders_store = []

@app.post("/orders")
async def create_order(request: OrderCreate):
    await failures.before_request()
    order_id = f"ORD-{uuid.uuid4().hex[:10].upper()}"
    try:
        async with httpx.AsyncClient(timeout=settings.inventory_timeout_seconds) as client:
            inventory = await client.post(f"{settings.inventory_service_url}/inventory/reservations",
                json={"sku": request.sku, "quantity": request.quantity})
            inventory.raise_for_status()
    except httpx.HTTPError as exc:
        DEPENDENCY_ERRORS.labels(SERVICE, "inventory", type(exc).__name__).inc()
        logger.exception("Inventory dependency failed", extra={"service": SERVICE, "event": "dependency_failure"})
        raise HTTPException(status_code=503, detail="Inventory dependency unavailable") from exc
    try:
        async with httpx.AsyncClient(timeout=settings.payment_timeout_seconds) as client:
            payment = await client.post(f"{settings.payments_service_url}/payments",
                json={"order_id": order_id, "amount": request.amount})
            payment.raise_for_status()
    except httpx.HTTPError as exc:
        DEPENDENCY_ERRORS.labels(SERVICE, "payments", type(exc).__name__).inc()
        logger.exception("Payment dependency failed", extra={"service": SERVICE, "event": "dependency_failure"})
        raise HTTPException(status_code=503, detail="Payment dependency unavailable") from exc
    result = {"order_id": order_id, "customer_id": request.customer_id, "sku": request.sku,
        "quantity": request.quantity, "amount": request.amount, "status": "confirmed",
        "payment_id": payment.json()["payment_id"]}
    orders_store.append(result)
    logger.info("Order confirmed", extra={"service": SERVICE, "event": "order_confirmed", "order_id": order_id})
    return result

@app.get("/orders")
def list_orders():
    return orders_store
