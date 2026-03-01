-- Sentinel AI — Cassandra Schema
-- Keyspace + table definitions for time-series storage

CREATE KEYSPACE IF NOT EXISTS sentinel
WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1};

-- Raw metric events from PSM/SMD/NAB datasets
CREATE TABLE IF NOT EXISTS sentinel.raw_metrics (
    server_id text,
    timestamp timestamp,
    source_dataset text,
    cpu double,
    memory double,
    disk_io double,
    net_throughput double,
    latency_ms double,
    error_rate double,
    anomaly_label int,
    PRIMARY KEY ((server_id), timestamp)
) WITH CLUSTERING ORDER BY (timestamp DESC)
AND default_time_to_live = 2592000;  -- 30 day TTL

-- Raw log events (synthetic, aligned to real anomaly labels)
CREATE TABLE IF NOT EXISTS sentinel.raw_logs (
    service text,
    timestamp timestamp,
    server_id text,
    level text,
    message text,
    PRIMARY KEY ((service), timestamp)
) WITH CLUSTERING ORDER BY (timestamp DESC)
AND default_time_to_live = 2592000;

-- Computed features from Spark batch/streaming jobs
CREATE TABLE IF NOT EXISTS sentinel.features (
    server_id text,
    feature_name text,
    timestamp timestamp,
    value double,
    PRIMARY KEY ((server_id, feature_name), timestamp)
) WITH CLUSTERING ORDER BY (timestamp DESC)
AND default_time_to_live = 2592000;

-- Detected anomaly events
CREATE TABLE IF NOT EXISTS sentinel.anomalies (
    service text,
    detected_at timestamp,
    server_id text,
    metric text,
    severity text,
    score double,
    predicted double,
    actual double,
    description text,
    PRIMARY KEY ((service), detected_at)
) WITH CLUSTERING ORDER BY (detected_at DESC)
AND default_time_to_live = 7776000;  -- 90 day TTL

-- Forecast cache (latest predictions)
CREATE TABLE IF NOT EXISTS sentinel.forecasts (
    server_id text,
    metric text,
    generated_at timestamp,
    horizon int,
    timestamps list<text>,
    predicted list<double>,
    lower_bound list<double>,
    upper_bound list<double>,
    PRIMARY KEY ((server_id, metric), generated_at)
) WITH CLUSTERING ORDER BY (generated_at DESC);
