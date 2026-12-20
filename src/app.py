import joblib
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Real-Time Fraud Detection API", version="1.0.0")
model = joblib.load("models/fraud_model.joblib")


class TransactionRequest(BaseModel):
    amount: float
    hour: int
    foreign_tx: int
    tx_count_1h: int


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/predict")
def predict_fraud(tx: TransactionRequest):
    features = np.array([[tx.amount, tx.hour, tx.foreign_tx, tx.tx_count_1h]])
    prob = float(model.predict_proba(features)[0][1])
    is_fraud = prob >= 0.5
    return {
        "prediction": "Fraudulent" if is_fraud else "Legitimate",
        "fraud_probability": round(prob, 4),
    }
