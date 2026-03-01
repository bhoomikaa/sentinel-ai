"""
Training loop for time-series forecasting models.

Features:
- AdamW optimizer with cosine annealing LR schedule
- Early stopping on validation loss
- Gradient clipping
- MLflow logging of all metrics, params, and artifacts
- Checkpoint saving
"""

import os
import time
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torch.optim.lr_scheduler import CosineAnnealingLR
from pathlib import Path

try:
    import mlflow
    import mlflow.pytorch
    HAS_MLFLOW = True
except ImportError:
    HAS_MLFLOW = False

from models.forecaster.config import TrainingConfig, LSTMConfig, TransformerConfig
from models.forecaster.dataset import load_dataset
from models.forecaster.lstm_model import LSTMForecaster
from models.forecaster.transformer_model import TransformerForecaster
from models.forecaster.evaluate import compute_metrics

CHECKPOINT_DIR = Path(__file__).parent.parent.parent / "checkpoints"


def build_model(config: TrainingConfig) -> nn.Module:
    """Build model based on config."""
    if config.model_type == "lstm":
        model_config = LSTMConfig(input_size=6)
        return LSTMForecaster(config=model_config, horizon=config.horizon)
    elif config.model_type == "transformer":
        model_config = TransformerConfig(input_size=6)
        return TransformerForecaster(config=model_config, horizon=config.horizon)
    else:
        raise ValueError(f"Unknown model type: {config.model_type}")


def train(config: TrainingConfig | None = None):
    """Run the full training pipeline."""
    config = config or TrainingConfig()
    device = torch.device(config.device)

    print("Sentinel AI — Model Training")
    print("=" * 60)
    print(f"Model: {config.model_type}")
    print(f"Target: {config.target_metric}")
    print(f"Window: {config.window_size} → Horizon: {config.horizon}")
    print(f"Device: {device}")

    # Setup MLflow
    if HAS_MLFLOW:
        mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "mlruns"))
        mlflow.set_experiment(config.mlflow_experiment)
        mlflow.start_run()
        mlflow.log_params({
            "model_type": config.model_type,
            "window_size": config.window_size,
            "horizon": config.horizon,
            "target_metric": config.target_metric,
            "batch_size": config.batch_size,
            "learning_rate": config.learning_rate,
            "max_epochs": config.max_epochs,
        })

    # Load data
    print("\nLoading datasets...")
    train_ds = load_dataset(config.data_source, "train", config.window_size, config.horizon, config.target_metric)
    val_ds = load_dataset(config.data_source, "val", config.window_size, config.horizon, config.target_metric)

    train_loader = DataLoader(train_ds, batch_size=config.batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_ds, batch_size=config.batch_size, shuffle=False, num_workers=0)

    print(f"  Train: {len(train_ds)} samples")
    print(f"  Val: {len(val_ds)} samples")

    # Build model
    model = build_model(config).to(device)
    param_count = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"\nModel parameters: {param_count:,}")

    # Optimizer and scheduler
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config.learning_rate,
        weight_decay=config.weight_decay,
    )
    scheduler = CosineAnnealingLR(optimizer, T_max=config.max_epochs)
    criterion = nn.MSELoss()

    # Training loop
    best_val_loss = float("inf")
    patience_counter = 0
    CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)

    print("\nTraining...")
    for epoch in range(config.max_epochs):
        # Train
        model.train()
        train_loss = 0.0
        n_batches = 0

        for x, y, _ in train_loader:
            x, y = x.to(device), y.to(device)

            optimizer.zero_grad()
            pred = model(x)
            loss = criterion(pred, y)
            loss.backward()

            # Gradient clipping
            torch.nn.utils.clip_grad_norm_(model.parameters(), config.grad_clip)

            optimizer.step()
            train_loss += loss.item()
            n_batches += 1

        train_loss /= max(n_batches, 1)
        scheduler.step()

        # Validate
        model.eval()
        val_loss = 0.0
        all_preds = []
        all_targets = []
        n_val = 0

        with torch.no_grad():
            for x, y, _ in val_loader:
                x, y = x.to(device), y.to(device)
                pred = model(x)
                loss = criterion(pred, y)
                val_loss += loss.item()
                n_val += 1
                all_preds.append(pred.cpu())
                all_targets.append(y.cpu())

        val_loss /= max(n_val, 1)

        # Compute metrics
        preds_cat = torch.cat(all_preds)
        targets_cat = torch.cat(all_targets)
        metrics = compute_metrics(preds_cat.numpy(), targets_cat.numpy())

        lr = scheduler.get_last_lr()[0]
        print(
            f"  Epoch {epoch+1:3d}/{config.max_epochs} | "
            f"Train Loss: {train_loss:.6f} | Val Loss: {val_loss:.6f} | "
            f"MAE: {metrics['mae']:.4f} | RMSE: {metrics['rmse']:.4f} | "
            f"LR: {lr:.2e}"
        )

        # MLflow logging
        if HAS_MLFLOW:
            mlflow.log_metrics({
                "train_loss": train_loss,
                "val_loss": val_loss,
                "mae": metrics["mae"],
                "rmse": metrics["rmse"],
                "mape": metrics["mape"],
                "lr": lr,
            }, step=epoch)

        # Early stopping
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            # Save best checkpoint
            ckpt_path = CHECKPOINT_DIR / f"best_{config.model_type}_{config.target_metric}.pt"
            torch.save({
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "optimizer_state_dict": optimizer.state_dict(),
                "val_loss": val_loss,
                "metrics": metrics,
                "config": config,
            }, ckpt_path)
        else:
            patience_counter += 1
            if patience_counter >= config.patience:
                print(f"\n  Early stopping at epoch {epoch+1} (patience={config.patience})")
                break

    # Final
    print(f"\nBest validation loss: {best_val_loss:.6f}")

    if HAS_MLFLOW:
        # Log model
        mlflow.pytorch.log_model(model, "model")
        mlflow.log_metric("best_val_loss", best_val_loss)
        mlflow.end_run()

    return model, best_val_loss


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Train Sentinel AI forecaster")
    parser.add_argument("--model", default="lstm", choices=["lstm", "transformer"])
    parser.add_argument("--target", default="cpu")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--source", default="combined")
    args = parser.parse_args()

    config = TrainingConfig(
        model_type=args.model,
        target_metric=args.target,
        max_epochs=args.epochs,
        batch_size=args.batch_size,
        data_source=args.source,
    )
    train(config)
