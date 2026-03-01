#!/usr/bin/env bash
# Sentinel AI — One-command setup
set -e

echo "=== Sentinel AI Setup ==="
cd "$(dirname "$0")/.."

echo "1. Creating .env from template..."
cp -n .env.example .env 2>/dev/null || true

echo "2. Starting Docker services..."
docker compose up -d

echo "3. Waiting for services (60s)..."
sleep 60

echo "4. Running Cassandra schema..."
(cat storage/cassandra_schema.cql | docker compose exec -T cassandra cqlsh) 2>/dev/null || \
  echo "  (Schema may already exist or Cassandra still starting — run manually if needed)"

echo "5. Downloading datasets..."
make download

echo "6. Preprocessing data..."
make preprocess

echo "=== Setup complete! ==="
echo "Next: make ingest   # Produce data to Kafka"
echo "      make train    # Train model"
echo "      make demo     # Open dashboard at http://localhost:3000"
