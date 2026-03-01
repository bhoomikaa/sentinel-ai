"""
Kafka producer — pushes preprocessed metrics and augmented logs to Kafka topics.

Reads from preprocessed Parquet files (real PSM/SMD/NAB data) and produces
events to server-metrics and server-logs topics.
"""

import json
import time
import argparse
import pandas as pd
from pathlib import Path
from confluent_kafka import Producer

try:
    from ingestion.config import (
        PRODUCER_CONFIG,
        KAFKA_METRICS_TOPIC,
        KAFKA_LOGS_TOPIC,
    )
except ImportError:
    from config import (
        PRODUCER_CONFIG,
        KAFKA_METRICS_TOPIC,
        KAFKA_LOGS_TOPIC,
    )

DATA_DIR = Path(__file__).parent.parent / "data"


def delivery_report(err, msg):
    """Callback for message delivery confirmation."""
    if err:
        print(f"  [error] Delivery failed: {err}")


def produce_metrics(producer: Producer, source: str = "combined", speed: float = 1.0):
    """Produce metric events from preprocessed Parquet files."""
    metrics_dir = DATA_DIR / "processed" / "metrics" / source

    for split in ["train", "val", "test"]:
        parquet_path = metrics_dir / f"{split}.parquet"
        if not parquet_path.exists():
            continue

        print(f"\nProducing metrics from {source}/{split}...")
        df = pd.read_parquet(parquet_path)

        count = 0
        for _, row in df.iterrows():
            event = {
                "timestamp": str(row["timestamp"]),
                "server_id": row["server_id"],
                "source_dataset": row.get("source_dataset", source),
                "cpu": float(row.get("cpu", 0)),
                "memory": float(row.get("memory", 0)),
                "disk_io": float(row.get("disk_io", 0)),
                "net_throughput": float(row.get("net_throughput", 0)),
                "latency_ms": float(row.get("latency_ms", 0)),
                "error_rate": float(row.get("error_rate", 0)),
                "anomaly_label": int(row.get("anomaly_label", 0)),
            }

            producer.produce(
                KAFKA_METRICS_TOPIC,
                key=row["server_id"].encode("utf-8"),
                value=json.dumps(event).encode("utf-8"),
                callback=delivery_report,
            )

            count += 1
            if count % 1000 == 0:
                producer.flush()
                print(f"  Produced {count:,} metric events...")
                if speed < 100:
                    time.sleep(1.0 / speed)

        producer.flush()
        print(f"  Completed {split}: {count:,} metric events")


def produce_logs(producer: Producer, source: str = "combined", speed: float = 1.0):
    """Produce log events from augmented log files."""
    logs_path = DATA_DIR / "processed" / "logs" / f"{source}_logs.jsonl"

    if not logs_path.exists():
        # Try sample
        logs_path = DATA_DIR / "sample" / "sample_logs.jsonl"

    if not logs_path.exists():
        print(f"  [skip] No logs found for {source}")
        return

    print(f"\nProducing logs from {logs_path.name}...")
    count = 0

    with open(logs_path) as f:
        for line in f:
            event = json.loads(line.strip())
            producer.produce(
                KAFKA_LOGS_TOPIC,
                key=event.get("server_id", "unknown").encode("utf-8"),
                value=json.dumps(event).encode("utf-8"),
                callback=delivery_report,
            )
            count += 1

            if count % 1000 == 0:
                producer.flush()
                print(f"  Produced {count:,} log events...")
                if speed < 100:
                    time.sleep(0.5 / speed)

    producer.flush()
    print(f"  Completed: {count:,} log events")


def main():
    parser = argparse.ArgumentParser(description="Sentinel AI Kafka Producer")
    parser.add_argument("--source", default="combined", choices=["psm", "smd", "nab", "combined", "sample"])
    parser.add_argument("--speed", type=float, default=100.0, help="Replay speed multiplier (higher = faster)")
    parser.add_argument("--metrics-only", action="store_true")
    parser.add_argument("--logs-only", action="store_true")
    args = parser.parse_args()

    producer = Producer(PRODUCER_CONFIG)
    print(f"Sentinel AI Kafka Producer — source={args.source}, speed={args.speed}x")
    print("=" * 60)

    if not args.logs_only:
        produce_metrics(producer, args.source, args.speed)
    if not args.metrics_only:
        produce_logs(producer, args.source, args.speed)

    producer.flush()
    print("\nAll events produced successfully.")


if __name__ == "__main__":
    main()
