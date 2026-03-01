"""
Spark Structured Streaming from Kafka.

Consumes the server-metrics topic, computes real-time windowed
aggregations (5min tumbling windows), and writes to Cassandra.
"""

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, DoubleType, IntegerType, TimestampType,
)

from processing.config import SPARK_CONFIG, KAFKA_BOOTSTRAP_SERVERS
from processing.feature_engineering import METRIC_COLS

# Schema for Kafka JSON messages
METRIC_SCHEMA = StructType([
    StructField("timestamp", StringType(), True),
    StructField("server_id", StringType(), True),
    StructField("source_dataset", StringType(), True),
    StructField("cpu", DoubleType(), True),
    StructField("memory", DoubleType(), True),
    StructField("disk_io", DoubleType(), True),
    StructField("net_throughput", DoubleType(), True),
    StructField("latency_ms", DoubleType(), True),
    StructField("error_rate", DoubleType(), True),
    StructField("anomaly_label", IntegerType(), True),
])


def create_spark_session() -> SparkSession:
    builder = SparkSession.builder
    for key, value in SPARK_CONFIG.items():
        builder = builder.config(key, value)
    return builder.getOrCreate()


def run_streaming():
    """Run Spark Structured Streaming from Kafka to Cassandra."""
    spark = create_spark_session()
    print("Sentinel AI — Spark Structured Streaming")
    print("=" * 60)

    # Read from Kafka
    raw_stream = (
        spark.readStream
        .format("kafka")
        .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP_SERVERS)
        .option("subscribe", "server-metrics")
        .option("startingOffsets", "latest")
        .load()
    )

    # Parse JSON
    parsed = (
        raw_stream
        .selectExpr("CAST(value AS STRING)")
        .select(F.from_json(F.col("value"), METRIC_SCHEMA).alias("data"))
        .select("data.*")
        .withColumn("event_time", F.to_timestamp("timestamp"))
    )

    # 5-minute tumbling window aggregations
    windowed = (
        parsed
        .withWatermark("event_time", "2 minutes")
        .groupBy(
            F.window("event_time", "5 minutes"),
            "server_id",
        )
        .agg(
            *[F.avg(m).alias(f"{m}_mean_5min") for m in METRIC_COLS],
            *[F.stddev(m).alias(f"{m}_std_5min") for m in METRIC_COLS],
            *[F.max(m).alias(f"{m}_max_5min") for m in METRIC_COLS],
            *[F.min(m).alias(f"{m}_min_5min") for m in METRIC_COLS],
            F.count("*").alias("event_count"),
        )
        .select(
            F.col("server_id"),
            F.col("window.start").alias("timestamp"),
            "*",
        )
    )

    # Write to Cassandra via foreachBatch
    def write_to_cassandra(batch_df, batch_id):
        if batch_df.count() == 0:
            return
        print(f"  Batch {batch_id}: {batch_df.count()} windowed records")

        # Pivot features to long format for Cassandra
        feature_cols = [c for c in batch_df.columns if c not in [
            "server_id", "timestamp", "window", "event_count"
        ]]

        for feat in feature_cols:
            feat_df = batch_df.select(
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

    query = (
        windowed.writeStream
        .outputMode("update")
        .foreachBatch(write_to_cassandra)
        .option("checkpointLocation", "/tmp/sentinel-streaming-checkpoint")
        .start()
    )

    print("Streaming started. Waiting for data...")
    query.awaitTermination()


if __name__ == "__main__":
    run_streaming()
