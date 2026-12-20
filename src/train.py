import os
import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

os.makedirs("models", exist_ok=True)

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("fraud-detection-rf")

df = pd.read_csv("data/transactions.csv")
X = df.drop(columns=["is_fraud"])
y = df["is_fraud"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

with mlflow.start_run(run_name="random_forest_baseline"):
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=8,
        random_state=42,
        class_weight="balanced",
    )
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    metrics = {
        "accuracy": accuracy_score(y_test, preds),
        "precision": precision_score(y_test, preds, zero_division=0),
        "recall": recall_score(y_test, preds, zero_division=0),
        "f1_score": f1_score(y_test, preds, zero_division=0),
    }

    joblib.dump(model, "models/fraud_model.joblib")

    mlflow.log_param("n_estimators", 100)
    mlflow.log_param("max_depth", 8)
    mlflow.log_metrics(metrics)

    try:
        mlflow.sklearn.log_model(
            model,
            name="model",
            registered_model_name="FraudRandomForest",
            skops_trusted_types=["sklearn.tree._tree.Tree"],
        )
    except TypeError:
        mlflow.sklearn.log_model(
            model,
            artifact_path="model",
            registered_model_name="FraudRandomForest",
        )

    print("Training complete. Metrics:", metrics)
