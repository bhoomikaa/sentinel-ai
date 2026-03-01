"""Evaluation metrics for time-series forecasting."""

import numpy as np


def compute_metrics(predictions: np.ndarray, targets: np.ndarray) -> dict:
    """
    Compute evaluation metrics.

    Args:
        predictions: [n_samples, horizon] or [n_samples]
        targets: [n_samples, horizon] or [n_samples]

    Returns:
        dict with mae, rmse, mape
    """
    predictions = predictions.flatten()
    targets = targets.flatten()

    # MAE
    mae = np.mean(np.abs(predictions - targets))

    # RMSE
    rmse = np.sqrt(np.mean((predictions - targets) ** 2))

    # MAPE (avoid division by zero)
    mask = np.abs(targets) > 1e-8
    if mask.sum() > 0:
        mape = np.mean(np.abs((targets[mask] - predictions[mask]) / targets[mask])) * 100
    else:
        mape = 0.0

    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "mape": float(mape),
    }


def compute_per_server_metrics(
    predictions: dict[str, np.ndarray],
    targets: dict[str, np.ndarray],
) -> dict[str, dict]:
    """Compute metrics broken down per server."""
    results = {}
    for server_id in predictions:
        if server_id in targets:
            results[server_id] = compute_metrics(predictions[server_id], targets[server_id])
    return results


def compute_per_metric_breakdown(
    predictions: np.ndarray,
    targets: np.ndarray,
    metric_names: list[str],
) -> dict[str, dict]:
    """Compute metrics broken down per target metric."""
    results = {}
    for i, name in enumerate(metric_names):
        if predictions.ndim > 1 and i < predictions.shape[1]:
            results[name] = compute_metrics(predictions[:, i], targets[:, i])
    return results
