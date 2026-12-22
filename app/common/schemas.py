from pydantic import BaseModel, Field

class FailureInjectionRequest(BaseModel):
    mode: str = Field(min_length=1)
    delay_seconds: float = Field(default=0, ge=0, le=20)
    error_rate: float = Field(default=0, ge=0, le=1)
    timeout_seconds: float | None = Field(default=None, gt=0, le=60)

class OrderCreate(BaseModel):
    customer_id: str
    sku: str
    quantity: int = Field(gt=0, le=100)
    amount: float = Field(gt=0)
