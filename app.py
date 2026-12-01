from decimal import Decimal, ROUND_HALF_UP

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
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


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Fee Calculator</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 600px; margin: 48px auto; padding: 0 20px; color: #202938; }
    h1 { margin-bottom: 8px; }
    p { color: #526174; }
    label { display: block; margin: 20px 0; font-weight: 600; }
    input { display: block; box-sizing: border-box; width: 100%; margin-top: 8px; padding: 12px; font: inherit; border: 1px solid #b8c4d3; border-radius: 6px; }
    button { padding: 12px 18px; border: 0; border-radius: 6px; background: #1769d2; color: white; font: inherit; font-weight: 600; cursor: pointer; }
    #result { margin-top: 20px; font-size: 1.2rem; font-weight: 700; }
    a { display: inline-block; margin-top: 18px; }
  </style>
</head>
<body>
  <h1>Fee Calculator</h1>
  <p>Enter a transaction amount and fee rate to calculate the fee.</p>
  <form id="fee-form">
    <label>Transaction amount
      <input id="amount" type="number" min="0" step="any" value="99.99" required>
    </label>
    <label>Fee rate (%)
      <input id="rate" type="number" min="0" step="any" value="2" required>
    </label>
    <button type="submit">Calculate fee</button>
  </form>
  <p id="result" role="status" aria-live="polite"></p>
  <a href="/docs">View API documentation</a>
  <script>
    document.getElementById("fee-form").addEventListener("submit", async (event) => {
      event.preventDefault();
      const result = document.getElementById("result");
      result.textContent = "Calculating…";
      try {
        const response = await fetch("/fees", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            amount: document.getElementById("amount").value,
            rate_percent: document.getElementById("rate").value
          })
        });
        const data = await response.json();
        if (!response.ok) {
          result.textContent = "Could not calculate fee. Check that both values are zero or greater.";
          return;
        }
        result.textContent = `Fee: ${data.fee}`;
      } catch (error) {
        result.textContent = "Could not reach the calculator. Please try again.";
      }
    });
  </script>
</body>
</html>"""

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
