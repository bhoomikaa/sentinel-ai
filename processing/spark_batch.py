"""
Spark batch feature engineering job.

Reads raw metrics from Cassandra, computes rolling features,
and writes computed features back to Cassandra features table.
"""

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from processing.config import SPARK_CONFIG
from processing.feature_engineering import compute_all_features, METRIC_COLS


def create_spark_session() -> SparkSession:
    """Create Spark session with Cassandra connector."""
    builder = SparkSession.builder
    for key, value in SPARK_CONFIG.items():
        builder = builder.config(key, value)
    return builder.getOrCreate()


def run_batch_features():
    """Run batch feature engineering on metrics stored in Cassandra."""
    spark = create_spark_session()
    print("Sentinel AI — Spark Batch Feature Engineering")
    print("=" * 60)

    # Read raw metrics from Cassandra
    print("Reading raw metrics from Cassandra...")
    df = (
        spark.read
        .format("org.apache.spark.sql.cassandra")
        .options(table="raw_metrics", keyspace="sentinel")
        .load()
    )

    row_count = df.count()
    server_count = df.select("server_id").distinct().count()
    print(f"  Loaded {row_count:,} rows from {server_count} servers")

    # Compute features
    print("\nComputing features...")
    featured_df = compute_all_features(df)

    feature_cols = [c for c in featured_df.columns if c not in [
        "timestamp", "server_id", "source_dataset", "anomaly_label",
        *METRIC_COLS
    ]]
    print(f"  Computed {len(feature_cols)} features per row")

    # Write features back to Cassandra in long format (feature_name, value)
    print("\nWriting features to Cassandra...")

    for feat in feature_cols:
        feat_df = featured_df.select(
            F.col("server_id"),
            F.lit(feat).alias("feature_name"),
            F.col("timestamp"),
            F.col(feat).alias("value"),
        )

        (
            feat_df.write
            .format("org.apache.spark.sql.cassandra")
            .options(table="features", keyspace="sentinel")
            .mode("append")
            .save()
        )

    print(f"  Written {len(feature_cols)} feature columns to Cassandra")
    print("\nBatch feature engineering complete!")

    spark.stop()


if __name__ == "__main__":
    run_batch_features()
