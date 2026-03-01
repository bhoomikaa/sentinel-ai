"""Kafka configuration for Sentinel AI ingestion pipeline."""

import os

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_METRICS_TOPIC = os.getenv("KAFKA_METRICS_TOPIC", "server-metrics")
KAFKA_LOGS_TOPIC = os.getenv("KAFKA_LOGS_TOPIC", "server-logs")

# Producer settings
PRODUCER_CONFIG = {
    "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
    "client.id": "sentinel-producer",
    "acks": "all",
    "retries": 3,
    "linger.ms": 5,
    "batch.size": 16384,
}

# Consumer settings
CONSUMER_CONFIG = {
    "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
    "group.id": "sentinel-consumer-group",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": True,
    "auto.commit.interval.ms": 5000,
}

# Serialization
VALUE_SERIALIZER = "json"
