#!/usr/bin/env bash
# Sentinel AI — Generate and ingest sample data
set -e

cd "$(dirname "$0")/.."

echo "=== Seeding Data ==="

# Ensure processed data exists (use sample if no full dataset)
if [ ! -d "data/processed/metrics" ]; then
  echo "Running preprocessor..."
  cd data && python preprocessor.py && python log_augmenter.py && cd ..
fi

echo "Producing to Kafka..."
PYTHONPATH=. python -m ingestion.kafka_producer --source sample --speed 100

echo "=== Seed complete. Run kafka_consumer in another terminal to write to Cassandra. ==="
