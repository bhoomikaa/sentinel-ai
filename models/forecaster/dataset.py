"""
PyTorch Dataset for time-series sliding windows.

Input: last N timesteps of features
Target: next M timesteps of target metric
"""

import numpy as np
import pandas as pd
import torch
from torch.utils.data import Dataset
from pathlib import Path

METRIC_COLS = ["cpu", "memory", "disk_io", "net_throughput", "latency_ms", "error_rate"]


class TimeSeriesDataset(Dataset):
    """
    Sliding window dataset for time-series forecasting.

    Each sample: (input_window, target_window, anomaly_labels)
    - input_window: [window_size, n_features] tensor
    - target_window: [horizon] tensor (single target metric)
    - anomaly_labels: [horizon] tensor of 0/1 labels
    """

    def __init__(
        self,
        data: pd.DataFrame | np.ndarray,
        window_size: int = 60,
        horizon: int = 12,
        target_col: str = "cpu",
        feature_cols: list[str] | None = None,
    ):
        self.window_size = window_size
        self.horizon = horizon
        self.target_col = target_col
        self.feature_cols = feature_cols or METRIC_COLS

        if isinstance(data, pd.DataFrame):
            self.features = data[self.feature_cols].values.astype(np.float32)
            target_idx = self.feature_cols.index(target_col) if target_col in self.feature_cols else 0
            self.targets = self.features[:, target_idx]
            self.labels = data["anomaly_label"].values if "anomaly_label" in data.columns else np.zeros(len(data))
        else:
            self.features = data.astype(np.float32)
            self.targets = self.features[:, 0]
            self.labels = np.zeros(len(data))

        self.n_samples = len(self.features) - window_size - horizon + 1

    def __len__(self):
        return max(0, self.n_samples)

    def __getitem__(self, idx):
        x = self.features[idx: idx + self.window_size]
        y = self.targets[idx + self.window_size: idx + self.window_size + self.horizon]
        labels = self.labels[idx + self.window_size: idx + self.window_size + self.horizon]

        return (
            torch.from_numpy(x),
            torch.from_numpy(y),
            torch.from_numpy(labels.astype(np.float32)),
        )


def load_dataset(
    source: str = "combined",
    split: str = "train",
    window_size: int = 60,
    horizon: int = 12,
    target_col: str = "cpu",
) -> TimeSeriesDataset:
    """Load a preprocessed dataset split and return a TimeSeriesDataset."""
    data_dir = Path(__file__).parent.parent.parent / "data" / "processed" / "metrics" / source

    parquet_path = data_dir / f"{split}.parquet"
    if not parquet_path.exists():
        # Fallback to sample
        parquet_path = Path(__file__).parent.parent.parent / "data" / "sample" / "sample_metrics.parquet"

    if not parquet_path.exists():
        raise FileNotFoundError(f"No data found at {parquet_path}")

    df = pd.read_parquet(parquet_path)
    df = df.sort_values("timestamp").reset_index(drop=True)

    # If multiple servers, concatenate (or filter to first server for simplicity)
    servers = df["server_id"].unique()
    if len(servers) > 1:
        df = df[df["server_id"] == servers[0]]

    return TimeSeriesDataset(
        data=df,
        window_size=window_size,
        horizon=horizon,
        target_col=target_col,
    )
