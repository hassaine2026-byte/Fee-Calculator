from decimal import Decimal, ROUND_HALF_UP

from fastapi import FastAPI
from pydantic import BaseModel, Field


CENT = Decimal("0.01")

app = FastAPI(title="Fee Calculator", version="0.1.0")


class FeeRequest(BaseModel):
    amount: Decimal = Field(ge=0, description="Transaction amount in currency units")
    rate_percent: Decimal = Field(ge=0, description="Fee rate as a percentage")


class FeeResponse(BaseModel):
    amount: Decimal
    rate_percent: Decimal
    fee: Decimal


def calculate_fee(amount: Decimal, rate_percent: Decimal) -> Decimal:
    """Calculate a non-negative transaction fee rounded to the nearest cent."""
    if amount < 0 or rate_percent < 0:
        raise ValueError("amount and rate_percent must be non-negative")

    return (amount * rate_percent / Decimal("100")).quantize(
        CENT, rounding=ROUND_HALF_UP
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/fees", response_model=FeeResponse)
def create_fee(request: FeeRequest) -> FeeResponse:
    return FeeResponse(
        amount=request.amount,
        rate_percent=request.rate_percent,
        fee=calculate_fee(request.amount, request.rate_percent),
    )
