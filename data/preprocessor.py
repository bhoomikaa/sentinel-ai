"""
Unified preprocessing pipeline for PSM, SMD, and NAB datasets.

Standardizes column names, aligns timestamps, handles missing values,
normalizes features, and splits into train/val/test by time.
"""

import os
import json
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
from sklearn.preprocessing import StandardScaler
import pickle

BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "raw"
PROCESSED_DIR = BASE_DIR / "processed"
METRICS_DIR = PROCESSED_DIR / "metrics"

# Columns we care about (unified schema)
UNIFIED_COLUMNS = [
    "timestamp", "server_id", "source_dataset",
    "cpu", "memory", "disk_io", "net_throughput",
    "latency_ms", "error_rate", "anomaly_label",
]

# PSM feature mapping (select most relevant from 25 features)
PSM_FEATURE_MAP = {
    0: "cpu",         # Feature 0 → CPU utilization
    1: "memory",      # Feature 1 → memory
    2: "disk_io",     # Feature 2 → disk I/O
    3: "net_throughput",  # Feature 3 → network throughput
    4: "latency_ms",  # Feature 4 → latency
    5: "error_rate",  # Feature 5 → error rate
}

# SMD machines to use (representative subset)
SMD_MACHINES = [
    "machine-1-1", "machine-1-2", "machine-1-5",
    "machine-2-1", "machine-2-3",
    "machine-3-2", "machine-3-4", "machine-3-7",
]

# SMD feature mapping (38 features, select key ones)
SMD_FEATURE_MAP = {
    0: "cpu",
    1: "memory",
    8: "disk_io",
    9: "net_throughput",
    24: "latency_ms",
    25: "error_rate",
}


def process_psm() -> pd.DataFrame:
    """Process PSM (eBay Pooled Server Metrics) dataset."""
    print("\nProcessing PSM dataset...")
    psm_dir = RAW_DIR / "psm"

    train_path = psm_dir / "train.csv"
    test_path = psm_dir / "test.csv"
    label_path = psm_dir / "test_label.csv"

    if not train_path.exists():
        print("  [skip] PSM data not found")
        return pd.DataFrame()

    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)
    labels_df = pd.read_csv(label_path)

    # Combine train + test
    train_df["anomaly_label"] = 0
    test_df["anomaly_label"] = labels_df.iloc[:, 0].values if len(labels_df) == len(test_df) else 0

    combined = pd.concat([train_df, test_df], ignore_index=True)

    # Generate timestamps (PSM doesn't have timestamps — use synthetic ones at 1-min intervals)
    base_time = datetime(2024, 1, 1)
    combined["timestamp"] = [base_time + timedelta(minutes=i) for i in range(len(combined))]
    combined["server_id"] = "psm-server-1"
    combined["source_dataset"] = "psm"

    # Map features to unified schema
    cols = combined.columns.tolist()
    numeric_cols = [c for c in cols if c not in ["timestamp", "server_id", "source_dataset", "anomaly_label"]]

    result = pd.DataFrame()
    result["timestamp"] = combined["timestamp"]
    result["server_id"] = combined["server_id"]
    result["source_dataset"] = combined["source_dataset"]
    result["anomaly_label"] = combined["anomaly_label"]

    # Map first 6 numeric features
    for i, metric in PSM_FEATURE_MAP.items():
        if i < len(numeric_cols):
            result[metric] = combined[numeric_cols[i]].values

    # Fill any missing unified columns
    for col in ["cpu", "memory", "disk_io", "net_throughput", "latency_ms", "error_rate"]:
        if col not in result.columns:
            result[col] = 0.0

    anomaly_rate = result["anomaly_label"].mean() * 100
    print(f"  PSM: {len(result):,} rows, {anomaly_rate:.1f}% anomaly rate")
    return result


def process_smd() -> pd.DataFrame:
    """Process SMD (Server Machine Dataset)."""
    print("\nProcessing SMD dataset...")
    smd_dir = RAW_DIR / "smd"
    train_dir = smd_dir / "train"
    test_dir = smd_dir / "test"
    label_dir = smd_dir / "test_label"

    if not train_dir.exists():
        print("  [skip] SMD data not found")
        return pd.DataFrame()

    all_frames = []
    base_time = datetime(2024, 3, 1)

    for machine in SMD_MACHINES:
        train_file = train_dir / f"{machine}.txt"
        test_file = test_dir / f"{machine}.txt"
        label_file = label_dir / f"{machine}.txt"

        if not train_file.exists():
            continue

        train_data = np.loadtxt(str(train_file), delimiter=",")
        test_data = np.loadtxt(str(test_file), delimiter=",")
        test_labels = np.loadtxt(str(label_file), delimiter=",") if label_file.exists() else np.zeros(len(test_data))

        # Combine
        data = np.vstack([train_data, test_data])
        labels = np.concatenate([np.zeros(len(train_data)), test_labels])

        df = pd.DataFrame()
        df["timestamp"] = [base_time + timedelta(minutes=i) for i in range(len(data))]
        df["server_id"] = f"smd-{machine}"
        df["source_dataset"] = "smd"
        df["anomaly_label"] = labels.astype(int)

        # Map features
        n_features = data.shape[1]
        for feat_idx, metric in SMD_FEATURE_MAP.items():
            if feat_idx < n_features:
                df[metric] = data[:, feat_idx]

        for col in ["cpu", "memory", "disk_io", "net_throughput", "latency_ms", "error_rate"]:
            if col not in df.columns:
                df[col] = 0.0

        all_frames.append(df)
        anomaly_rate = df["anomaly_label"].mean() * 100
        print(f"  {machine}: {len(df):,} rows, {anomaly_rate:.1f}% anomaly rate")

    if not all_frames:
        return pd.DataFrame()

    result = pd.concat(all_frames, ignore_index=True)
    print(f"  SMD total: {len(result):,} rows from {len(all_frames)} machines")
    return result


def process_nab() -> pd.DataFrame:
    """Process NAB (Numenta Anomaly Benchmark) AWS and known-cause subsets."""
    print("\nProcessing NAB dataset...")
    nab_dir = RAW_DIR / "nab"

    all_frames = []
    base_server_id = 0

    for subdir_name in ["realAWSCloudwatch", "realKnownCause"]:
        subdir = nab_dir / subdir_name
        if not subdir.exists():
            continue

        # Load labels
        label_file = nab_dir / "labels" / "combined_labels.json"
        labels_dict = {}
        if label_file.exists():
            with open(label_file) as f:
                all_labels = json.load(f)
            for key, timestamps in all_labels.items():
                if subdir_name in key:
                    labels_dict[key] = [pd.Timestamp(t) for t in timestamps]

        for csv_file in sorted(subdir.glob("*.csv")):
            df = pd.read_csv(csv_file)
            if "timestamp" not in df.columns or "value" not in df.columns:
                continue

            df["timestamp"] = pd.to_datetime(df["timestamp"])
            server_id = f"nab-{csv_file.stem}"

            # Determine anomaly labels from NAB label file
            label_key = f"{subdir_name}/{csv_file.name}"
            anomaly_timestamps = labels_dict.get(label_key, [])

            df["anomaly_label"] = 0
            for at in anomaly_timestamps:
                # Mark a window around each anomaly timestamp
                mask = (df["timestamp"] >= at - timedelta(minutes=5)) & \
                       (df["timestamp"] <= at + timedelta(minutes=5))
                df.loc[mask, "anomaly_label"] = 1

            # NAB is univariate — map "value" to a metric based on filename
            metric_col = "cpu"  # default
            name_lower = csv_file.stem.lower()
            if "cpu" in name_lower:
                metric_col = "cpu"
            elif "network" in name_lower or "bytes" in name_lower:
                metric_col = "net_throughput"
            elif "disk" in name_lower:
                metric_col = "disk_io"
            elif "latency" in name_lower:
                metric_col = "latency_ms"
            elif "temperature" in name_lower:
                metric_col = "cpu"  # Use cpu slot for temperature

            result_df = pd.DataFrame()
            result_df["timestamp"] = df["timestamp"]
            result_df["server_id"] = server_id
            result_df["source_dataset"] = "nab"
            result_df["anomaly_label"] = df["anomaly_label"]

            for col in ["cpu", "memory", "disk_io", "net_throughput", "latency_ms", "error_rate"]:
                result_df[col] = df["value"].values if col == metric_col else 0.0

            all_frames.append(result_df)
            anomaly_rate = result_df["anomaly_label"].mean() * 100
            print(f"  {csv_file.stem}: {len(result_df):,} rows, {anomaly_rate:.1f}% anomaly rate")
            base_server_id += 1

    if not all_frames:
        return pd.DataFrame()

    result = pd.concat(all_frames, ignore_index=True)
    print(f"  NAB total: {len(result):,} rows from {len(all_frames)} series")
    return result


def normalize_and_split(df: pd.DataFrame, source: str):
    """Normalize features and split into train/val/test by time."""
    if df.empty:
        return

    print(f"\n  Normalizing and splitting {source}...")
    metric_cols = ["cpu", "memory", "disk_io", "net_throughput", "latency_ms", "error_rate"]

    # Forward fill missing values
    df[metric_cols] = df[metric_cols].ffill().fillna(0.0)

    # Temporal split: 70/15/15
    df = df.sort_values("timestamp").reset_index(drop=True)
    n = len(df)
    train_end = int(n * 0.70)
    val_end = int(n * 0.85)

    train_df = df.iloc[:train_end].copy()
    val_df = df.iloc[train_end:val_end].copy()
    test_df = df.iloc[val_end:].copy()

    # Fit scaler on train only (no data leakage)
    scaler = StandardScaler()
    train_df[metric_cols] = scaler.fit_transform(train_df[metric_cols])
    val_df[metric_cols] = scaler.transform(val_df[metric_cols])
    test_df[metric_cols] = scaler.transform(test_df[metric_cols])

    # Save
    out_dir = METRICS_DIR / source
    out_dir.mkdir(parents=True, exist_ok=True)

    train_df.to_parquet(out_dir / "train.parquet", index=False)
    val_df.to_parquet(out_dir / "val.parquet", index=False)
    test_df.to_parquet(out_dir / "test.parquet", index=False)

    # Save scaler for inverse transform later
    with open(out_dir / "scaler.pkl", "wb") as f:
        pickle.dump(scaler, f)

    print(f"  {source}: train={len(train_df):,}, val={len(val_df):,}, test={len(test_df):,}")


def create_sample_data():
    """Create a small committed sample for people to test without downloading."""
    print("\nCreating sample data...")
    sample_dir = BASE_DIR / "sample"
    sample_dir.mkdir(parents=True, exist_ok=True)

    # Generate a small synthetic sample
    np.random.seed(42)
    n_samples = 1000
    base_time = datetime(2024, 1, 1)

    timestamps = [base_time + timedelta(minutes=i) for i in range(n_samples)]

    # Create realistic patterns with anomalies
    t = np.arange(n_samples)
    cpu = 40 + 20 * np.sin(t * 2 * np.pi / 1440) + np.random.randn(n_samples) * 3
    memory = 55 + 10 * np.sin(t * 2 * np.pi / 1440 + 1) + np.random.randn(n_samples) * 2
    disk_io = 30 + 15 * np.sin(t * 2 * np.pi / 720) + np.random.randn(n_samples) * 4
    net_throughput = 500 + 200 * np.sin(t * 2 * np.pi / 1440) + np.random.randn(n_samples) * 50
    latency_ms = 20 + 5 * np.sin(t * 2 * np.pi / 360) + np.random.randn(n_samples) * 2
    error_rate = np.clip(np.random.exponential(0.5, n_samples), 0, 10)

    # Inject anomalies
    anomaly_label = np.zeros(n_samples, dtype=int)
    anomaly_ranges = [(200, 220), (500, 515), (750, 770), (900, 910)]
    for start, end in anomaly_ranges:
        anomaly_label[start:end] = 1
        cpu[start:end] += 30
        latency_ms[start:end] *= 3
        error_rate[start:end] += 5

    df = pd.DataFrame({
        "timestamp": timestamps,
        "server_id": "sample-server-1",
        "source_dataset": "sample",
        "cpu": np.clip(cpu, 0, 100),
        "memory": np.clip(memory, 0, 100),
        "disk_io": np.clip(disk_io, 0, 100),
        "net_throughput": np.clip(net_throughput, 0, 2000),
        "latency_ms": np.clip(latency_ms, 0, 500),
        "error_rate": np.clip(error_rate, 0, 20),
        "anomaly_label": anomaly_label,
    })

    df.to_parquet(sample_dir / "sample_metrics.parquet", index=False)
    df.to_csv(sample_dir / "sample_metrics.csv", index=False)
    print(f"  Sample: {len(df)} rows with {anomaly_label.sum()} anomaly points")


def main():
    print("Sentinel AI — Data Preprocessor")
    print("=" * 60)

    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    # Process each dataset
    psm_df = process_psm()
    smd_df = process_smd()
    nab_df = process_nab()

    # Normalize and split each
    if not psm_df.empty:
        normalize_and_split(psm_df, "psm")
    if not smd_df.empty:
        normalize_and_split(smd_df, "smd")
    if not nab_df.empty:
        normalize_and_split(nab_df, "nab")

    # Create sample data
    create_sample_data()

    # Combined dataset
    frames = [df for df in [psm_df, smd_df, nab_df] if not df.empty]
    if frames:
        combined = pd.concat(frames, ignore_index=True)
        normalize_and_split(combined, "combined")
        print(f"\nCombined dataset: {len(combined):,} total rows")

    print("\nPreprocessing complete! Output in data/processed/")


if __name__ == "__main__":
    main()
