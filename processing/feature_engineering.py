"""
Shared feature extraction logic used by both batch and streaming Spark jobs.

Features computed per server:
- Rolling mean/std/min/max over 5min, 15min, 1hr, 6hr windows
- Rate of change (first derivative)
- Cross-metric correlations (CPU vs latency)
- Z-scores relative to rolling statistics
"""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window

# Metric columns to compute features for
METRIC_COLS = ["cpu", "memory", "disk_io", "net_throughput", "latency_ms", "error_rate"]

# Rolling window sizes (in rows — each row ≈ 1 minute)
WINDOW_SIZES = {
    "5min": 5,
    "15min": 15,
    "1hr": 60,
    "6hr": 360,
}


def compute_rolling_features(df: DataFrame) -> DataFrame:
    """Compute rolling statistics for each metric per server."""
    result = df

    for metric in METRIC_COLS:
        for window_name, window_size in WINDOW_SIZES.items():
            w = Window.partitionBy("server_id").orderBy("timestamp").rowsBetween(
                -window_size, 0
            )

            result = result.withColumn(
                f"{metric}_mean_{window_name}", F.avg(metric).over(w)
            ).withColumn(
                f"{metric}_std_{window_name}", F.stddev(metric).over(w)
            ).withColumn(
                f"{metric}_min_{window_name}", F.min(metric).over(w)
            ).withColumn(
                f"{metric}_max_{window_name}", F.max(metric).over(w)
            )

    return result


def compute_rate_of_change(df: DataFrame) -> DataFrame:
    """Compute first derivative (rate of change) for each metric."""
    result = df

    w_prev = Window.partitionBy("server_id").orderBy("timestamp").rowsBetween(-1, -1)

    for metric in METRIC_COLS:
        result = result.withColumn(
            f"{metric}_prev", F.lag(metric, 1).over(
                Window.partitionBy("server_id").orderBy("timestamp")
            )
        ).withColumn(
            f"{metric}_roc", F.col(metric) - F.col(f"{metric}_prev")
        ).drop(f"{metric}_prev")

    return result


def compute_z_scores(df: DataFrame) -> DataFrame:
    """Compute Z-scores relative to 1hr rolling statistics."""
    result = df

    for metric in METRIC_COLS:
        mean_col = f"{metric}_mean_1hr"
        std_col = f"{metric}_std_1hr"

        if mean_col in df.columns and std_col in df.columns:
            result = result.withColumn(
                f"{metric}_zscore",
                F.when(
                    F.col(std_col) > 0,
                    (F.col(metric) - F.col(mean_col)) / F.col(std_col)
                ).otherwise(0.0)
            )

    return result


def compute_cross_correlations(df: DataFrame) -> DataFrame:
    """Compute cross-metric correlations (e.g., CPU vs latency)."""
    correlation_pairs = [
        ("cpu", "latency_ms"),
        ("cpu", "memory"),
        ("memory", "disk_io"),
        ("net_throughput", "error_rate"),
    ]

    result = df
    w = Window.partitionBy("server_id").orderBy("timestamp").rowsBetween(-30, 0)

    for m1, m2 in correlation_pairs:
        if m1 in df.columns and m2 in df.columns:
            result = result.withColumn(
                f"{m1}_{m2}_corr",
                F.corr(m1, m2).over(w)
            )

    return result


def compute_all_features(df: DataFrame) -> DataFrame:
    """Run the full feature engineering pipeline."""
    df = compute_rolling_features(df)
    df = compute_rate_of_change(df)
    df = compute_z_scores(df)
    df = compute_cross_correlations(df)

    # Fill nulls from window edges
    feature_cols = [c for c in df.columns if c not in [
        "timestamp", "server_id", "source_dataset", "anomaly_label",
        *METRIC_COLS
    ]]
    for col in feature_cols:
        df = df.withColumn(col, F.coalesce(F.col(col), F.lit(0.0)))

    return df
