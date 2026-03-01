#!/usr/bin/env bash
# Sentinel AI — Train model, optimize, and prepare for serving
set -e

cd "$(dirname "$0")/.."

echo "=== Train and Deploy ==="

echo "1. Training forecaster..."
PYTHONPATH=. python -m models.forecaster.train

echo "2. Optuna hyperparameter tuning..."
PYTHONPATH=. python -m models.optimization.optuna_tuner

echo "3. ONNX export..."
PYTHONPATH=. python -m models.optimization.onnx_export

echo "4. Quantization..."
PYTHONPATH=. python -m models.optimization.quantize

echo "5. Building FAISS index..."
PYTHONPATH=. python -m models.embeddings.index_builder

echo "=== Done! Register model in MLflow and pack for TorchServe. ==="
