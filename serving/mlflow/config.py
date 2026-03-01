"""MLflow tracking server configuration."""

import os

MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MLFLOW_ARTIFACT_ROOT = os.getenv("MLFLOW_ARTIFACT_ROOT", "/mlflow/artifacts")
MLFLOW_BACKEND_STORE = os.getenv("MLFLOW_BACKEND_STORE", "sqlite:///mlflow/mlflow.db")

EXPERIMENT_NAME = "sentinel-forecaster"
MODEL_NAME = "sentinel-forecaster"
