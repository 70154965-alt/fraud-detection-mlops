from pathlib import Path
from typing import Any
import joblib
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Fraud Detection API", version="1.0.0")

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_CANDIDATES = [
    BASE_DIR / "models" / "fraud_model.joblib",
    BASE_DIR / "fraud_model.joblib",
]

REQUEST_COUNT = 0
FRAUD_COUNT = 0


class TransactionInput(BaseModel):
    amount: float = Field(..., ge=0)
    hour: int = Field(..., ge=0, le=23)
    foreign_tx: int = Field(..., ge=0, le=1)
    tx_count_1h: int = Field(..., ge=0)


def load_model() -> Any:
    for path in MODEL_CANDIDATES:
        if path.exists():
            return joblib.load(path)
    return None


MODEL = load_model()


def score_transaction(payload: TransactionInput) -> dict[str, Any]:
    global REQUEST_COUNT, FRAUD_COUNT
    if MODEL is None:
        raise HTTPException(status_code=503, detail="Model file models/fraud_model.joblib not found")

    features = np.array(
        [[payload.amount, payload.hour, payload.foreign_tx, payload.tx_count_1h]],
        dtype=float,
    )
    if hasattr(MODEL, "predict_proba"):
        prob = float(MODEL.predict_proba(features)[0][1])
    else:
        pred_val = int(MODEL.predict(features)[0])
        prob = 1.0 if pred_val == 1 else 0.0

    is_fraud = prob >= 0.5
    REQUEST_COUNT += 1
    if is_fraud:
        FRAUD_COUNT += 1

    return {
        "prediction": "Fraudulent" if is_fraud else "Legitimate",
        "fraud_probability": round(prob, 4),
    }


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Fraud Detection API</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 520px; margin: 40px auto; padding: 0 16px; }
    label { display: block; margin-top: 12px; font-weight: 600; }
    input { width: 100%; padding: 8px; margin-top: 4px; box-sizing: border-box; }
    button { margin-top: 16px; padding: 10px 16px; cursor: pointer; }
    pre { background: #f4f4f4; padding: 12px; margin-top: 16px; border-radius: 6px; }
  </style>
</head>
<body>
  <h2>Real-Time Fraud Detection</h2>
  <form id="f">
    <label>Amount <input type="number" step="any" name="amount" value="950" required /></label>
    <label>Hour (0-23) <input type="number" min="0" max="23" name="hour" value="2" required /></label>
    <label>Foreign Tx (0/1) <input type="number" min="0" max="1" name="foreign_tx" value="1" required /></label>
    <label>Tx Count 1h <input type="number" min="0" name="tx_count_1h" value="7" required /></label>
    <button type="submit">Run /predict (POST)</button>
  </form>
  <pre id="out">Ready</pre>
  <script>
    document.getElementById("f").addEventListener("submit", async (e) => {
      e.preventDefault();
      const fd = new FormData(e.target);
      const body = {
        amount: Number(fd.get("amount")),
        hour: Number(fd.get("hour")),
        foreign_tx: Number(fd.get("foreign_tx")),
        tx_count_1h: Number(fd.get("tx_count_1h")),
      };
      const res = await fetch("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      document.getElementById("out").textContent = JSON.stringify(await res.json(), null, 2);
    });
  </script>
</body>
</html>
"""


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "model_loaded": MODEL is not None}


@app.get("/metrics", response_class=PlainTextResponse)
def metrics() -> str:
    return (
        "# HELP fraud_requests_total Total fraud prediction requests\n"
        "# TYPE fraud_requests_total counter\n"
        f"fraud_requests_total {REQUEST_COUNT}\n"
        "# HELP fraud_predictions_total Total fraudulent predictions\n"
        "# TYPE fraud_predictions_total counter\n"
        f"fraud_predictions_total {FRAUD_COUNT}\n"
    )


@app.post("/predict")
def predict(payload: TransactionInput) -> dict[str, Any]:
    return score_transaction(payload)
