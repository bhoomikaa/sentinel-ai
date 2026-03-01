"""
Hyperparameter optimization with Optuna.

Search space: learning_rate, hidden_size, num_layers, dropout, batch_size, window_size
Objective: minimize validation RMSE
Sampler: TPE with MedianPruner
"""

import os
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

try:
    import optuna
    from optuna.integration import MLflowCallback
    HAS_OPTUNA = True
except ImportError:
    HAS_OPTUNA = False

try:
    import mlflow
    HAS_MLFLOW = True
except ImportError:
    HAS_MLFLOW = False

from models.forecaster.dataset import load_dataset
from models.forecaster.lstm_model import LSTMForecaster
from models.forecaster.transformer_model import TransformerForecaster
from models.forecaster.config import LSTMConfig, TransformerConfig, TrainingConfig
from models.forecaster.evaluate import compute_metrics


def create_objective(model_type: str = "lstm", data_source: str = "combined", target: str = "cpu"):
    """Create an Optuna objective function."""

    def objective(trial: optuna.Trial) -> float:
        # Suggest hyperparameters
        lr = trial.suggest_float("learning_rate", 1e-5, 1e-2, log=True)
        hidden_size = trial.suggest_categorical("hidden_size", [64, 128, 256])
        num_layers = trial.suggest_int("num_layers", 1, 4)
        dropout = trial.suggest_float("dropout", 0.0, 0.5)
        batch_size = trial.suggest_categorical("batch_size", [32, 64, 128])
        window_size = trial.suggest_categorical("window_size", [30, 60, 120])
        horizon = 12

        # Build model
        if model_type == "lstm":
            config = LSTMConfig(
                input_size=6,
                hidden_size=hidden_size,
                num_layers=num_layers,
                dropout=dropout,
            )
            model = LSTMForecaster(config=config, horizon=horizon)
        else:
            config = TransformerConfig(
                input_size=6,
                d_model=hidden_size,
                nhead=8 if hidden_size >= 128 else 4,
                num_encoder_layers=num_layers,
                dropout=dropout,
            )
            model = TransformerForecaster(config=config, horizon=horizon)

        # Load data
        train_ds = load_dataset(data_source, "train", window_size, horizon, target)
        val_ds = load_dataset(data_source, "val", window_size, horizon, target)

        train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False)

        # Train
        optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-5)
        criterion = nn.MSELoss()

        n_epochs = 20  # Fewer epochs for tuning
        for epoch in range(n_epochs):
            model.train()
            for x, y, _ in train_loader:
                optimizer.zero_grad()
                pred = model(x)
                loss = criterion(pred, y)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                optimizer.step()

            # Validate
            model.eval()
            all_preds, all_targets = [], []
            with torch.no_grad():
                for x, y, _ in val_loader:
                    pred = model(x)
                    all_preds.append(pred)
                    all_targets.append(y)

            preds = torch.cat(all_preds).numpy()
            targets = torch.cat(all_targets).numpy()
            metrics = compute_metrics(preds, targets)

            # Report for pruning
            trial.report(metrics["rmse"], epoch)
            if trial.should_prune():
                raise optuna.TrialPruned()

        return metrics["rmse"]

    return objective


def run_optimization(
    model_type: str = "lstm",
    data_source: str = "combined",
    target: str = "cpu",
    n_trials: int = 50,
):
    """Run Optuna hyperparameter optimization."""
    if not HAS_OPTUNA:
        raise ImportError("optuna required: pip install optuna")

    print("Sentinel AI — Optuna Hyperparameter Optimization")
    print("=" * 60)
    print(f"Model: {model_type}, Target: {target}, Trials: {n_trials}")

    # Create study
    study = optuna.create_study(
        direction="minimize",
        sampler=optuna.samplers.TPESampler(seed=42),
        pruner=optuna.pruners.MedianPruner(n_startup_trials=5),
        study_name=f"sentinel-{model_type}-{target}",
    )

    # Callback for MLflow logging
    callbacks = []
    if HAS_MLFLOW:
        mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "mlruns"))
        callbacks.append(MLflowCallback(
            tracking_uri=mlflow.get_tracking_uri(),
            metric_name="val_rmse",
        ))

    # Run optimization
    objective = create_objective(model_type, data_source, target)
    study.optimize(objective, n_trials=n_trials, callbacks=callbacks)

    # Report results
    print(f"\nBest trial:")
    print(f"  RMSE: {study.best_value:.6f}")
    print(f"  Params: {study.best_params}")

    return study


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="lstm", choices=["lstm", "transformer"])
    parser.add_argument("--target", default="cpu")
    parser.add_argument("--trials", type=int, default=50)
    parser.add_argument("--source", default="combined")
    args = parser.parse_args()

    run_optimization(args.model, args.source, args.target, args.trials)
