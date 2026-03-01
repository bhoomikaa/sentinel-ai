"""
Kafka consumer — consumes from server-metrics and server-logs topics
and writes raw events to Cassandra.
"""

import json
import signal
import argparse
from confluent_kafka import Consumer, KafkaError
from datetime import datetime

import sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent.parent))

from storage.cassandra_client import CassandraClient
from ingestion.config import (
    CONSUMER_CONFIG,
    KAFKA_METRICS_TOPIC,
    KAFKA_LOGS_TOPIC,
)

running = True


def signal_handler(sig, frame):
    global running
    print("\nShutting down consumer...")
    running = False


signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)


def consume_and_store(topics: list[str], batch_size: int = 100):
    """Consume from Kafka topics and write to Cassandra."""
    consumer = Consumer(CONSUMER_CONFIG)
    consumer.subscribe(topics)

    db = CassandraClient()
    db.connect()

    print(f"Consuming from topics: {topics}")
    print(f"Writing to Cassandra (batch size: {batch_size})")
    print("=" * 60)

    metrics_count = 0
    logs_count = 0
    metrics_batch = []
    logs_batch = []

    try:
        while running:
            msg = consumer.poll(timeout=1.0)
            if msg is None:
                continue

            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                print(f"  [error] {msg.error()}")
                continue

            topic = msg.topic()
            value = json.loads(msg.value().decode("utf-8"))

            if topic == KAFKA_METRICS_TOPIC:
                metrics_batch.append(value)
                metrics_count += 1

                if len(metrics_batch) >= batch_size:
                    db.insert_metrics_batch(metrics_batch)
                    metrics_batch = []

            elif topic == KAFKA_LOGS_TOPIC:
                logs_batch.append(value)
                logs_count += 1

                if len(logs_batch) >= batch_size:
                    db.insert_logs_batch(logs_batch)
                    logs_batch = []

            if (metrics_count + logs_count) % 5000 == 0:
                print(f"  Consumed: {metrics_count:,} metrics, {logs_count:,} logs")

        # Flush remaining
        if metrics_batch:
            db.insert_metrics_batch(metrics_batch)
        if logs_batch:
            db.insert_logs_batch(logs_batch)

    finally:
        consumer.close()
        db.close()
        print(f"\nFinal: {metrics_count:,} metrics, {logs_count:,} logs written to Cassandra")


def main():
    parser = argparse.ArgumentParser(description="Sentinel AI Kafka Consumer")
    parser.add_argument("--batch-size", type=int, default=100)
    parser.add_argument("--metrics-only", action="store_true")
    parser.add_argument("--logs-only", action="store_true")
    args = parser.parse_args()

    topics = []
    if not args.logs_only:
        topics.append(KAFKA_METRICS_TOPIC)
    if not args.metrics_only:
        topics.append(KAFKA_LOGS_TOPIC)

    print("Sentinel AI Kafka Consumer")
    print("=" * 60)
    consume_and_store(topics, args.batch_size)


if __name__ == "__main__":
    main()
