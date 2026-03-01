"""
Generate synthetic log messages aligned to real anomaly timestamps.

Strategy:
- Read anomaly labels from real datasets (PSM, SMD, NAB)
- Pre-anomaly window (5-10 min before): increase WARN log frequency
- During anomaly: generate ERROR/CRITICAL logs with realistic messages
- Post-anomaly: recovery logs (INFO level)
- Normal periods: sparse INFO/DEBUG logs at realistic rates

NOTE: This is clearly documented as synthetic augmentation, not real log data.
The metrics are real; only the text logs are generated.
"""

import json
import random
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

BASE_DIR = Path(__file__).parent
PROCESSED_DIR = BASE_DIR / "processed"
LOGS_DIR = PROCESSED_DIR / "logs"

# Realistic log message templates
TEMPLATES = {
    "DEBUG": [
        "Health check passed for {service} on {server_id}",
        "Cache hit ratio: {value:.1f}% for {service}",
        "Connection pool stats: active={active}, idle={idle}",
        "GC pause: {value:.1f}ms (gen {gen})",
        "Scheduled task {task} completed in {value:.0f}ms",
        "Metrics batch flushed: {count} data points",
    ],
    "INFO": [
        "{service} request processed in {value:.0f}ms",
        "Server {server_id}: CPU={cpu:.1f}%, Memory={mem:.1f}%",
        "Incoming connection from 10.0.{subnet}.{host}",
        "Configuration reloaded for {service}",
        "Batch job {task} started on {server_id}",
        "Heartbeat: {service} on {server_id} is healthy",
        "Worker thread pool: {active}/{total} threads active",
        "Request queue depth: {count} pending",
    ],
    "WARN": [
        "High CPU utilization on {server_id}: {cpu:.1f}% (threshold: 80%)",
        "Memory usage elevated on {server_id}: {mem:.1f}%",
        "Disk I/O latency spike on {server_id}: {value:.0f}ms",
        "Connection pool nearing capacity: {active}/{total} on {service}",
        "Response time degradation: {value:.0f}ms (p99) for {service}",
        "Retry attempt {attempt}/3 for {service} request on {server_id}",
        "Network throughput drop detected on {server_id}: {value:.0f} KB/s",
        "Queue backlog growing on {service}: {count} messages pending",
        "Slow query detected on {server_id}: {value:.0f}ms",
        "SSL certificate expires in {days} days for {service}",
    ],
    "ERROR": [
        "Connection refused: {service} on {server_id}:{port}",
        "Timeout waiting for response from {service} after {value:.0f}ms",
        "Memory threshold exceeded on {server_id}: {mem:.1f}% (critical: 95%)",
        "Disk write failure on {server_id}: I/O error at block {block}",
        "Connection pool exhausted on {server_id}: max={total} connections",
        "Request failed with status 503: {service} unavailable",
        "Database query timeout on {server_id}: query exceeded {value:.0f}ms limit",
        "Network packet loss detected: {value:.1f}% on {server_id}",
        "Service health check failed: {service} on {server_id} (attempt {attempt})",
        "Circuit breaker OPEN for {service}: {count} consecutive failures",
    ],
    "CRITICAL": [
        "ALERT: {service} on {server_id} is DOWN — no response for {value:.0f}s",
        "CRITICAL: Memory exhaustion on {server_id} — OOM killer invoked, {mem:.1f}%",
        "CRITICAL: Cascading failure detected — {service} → downstream services affected",
        "CRITICAL: Data loss risk — replication lag exceeds {value:.0f}s on {server_id}",
        "CRITICAL: CPU saturation on {server_id}: {cpu:.1f}% — process throttling active",
        "EMERGENCY: Disk full on {server_id} — write operations suspended",
        "CRITICAL: Network partition detected — {server_id} isolated from cluster",
        "CRITICAL: Error rate spike on {service}: {value:.1f}% of requests failing",
    ],
}

SERVICES = [
    "api-gateway", "auth-service", "user-service", "order-service",
    "payment-service", "inventory-service", "notification-service",
    "search-service", "analytics-service", "cache-service",
]

TASKS = ["data-sync", "index-rebuild", "backup-job", "metric-aggregation", "log-rotation"]


def _fill_template(template: str, server_id: str, metric_values: dict) -> str:
    """Fill a log template with realistic values."""
    cpu = metric_values.get("cpu", random.uniform(20, 60))
    mem = metric_values.get("memory", random.uniform(30, 70))
    value = metric_values.get("latency_ms", random.uniform(10, 200))

    return template.format(
        server_id=server_id,
        service=random.choice(SERVICES),
        cpu=cpu,
        mem=mem,
        value=value,
        active=random.randint(5, 50),
        idle=random.randint(1, 10),
        total=random.randint(50, 200),
        gen=random.randint(0, 2),
        task=random.choice(TASKS),
        count=random.randint(1, 500),
        subnet=random.randint(1, 10),
        host=random.randint(1, 254),
        port=random.choice([8080, 8443, 9042, 9200, 5432, 6379]),
        block=random.randint(1000, 9999),
        attempt=random.randint(1, 3),
        days=random.randint(1, 30),
    )


def generate_logs_for_metrics(metrics_df: pd.DataFrame) -> list[dict]:
    """Generate log entries aligned to real metric data and anomaly labels."""
    logs = []

    servers = metrics_df["server_id"].unique()

    for server_id in servers:
        server_df = metrics_df[metrics_df["server_id"] == server_id].sort_values("timestamp")

        if server_df.empty:
            continue

        # Find anomaly windows
        anomaly_mask = server_df["anomaly_label"] == 1
        anomaly_indices = server_df.index[anomaly_mask].tolist()

        # Process each row
        for idx, row in server_df.iterrows():
            ts = row["timestamp"]
            is_anomaly = row["anomaly_label"] == 1

            metric_vals = {
                "cpu": row.get("cpu", 0),
                "memory": row.get("memory", 0),
                "disk_io": row.get("disk_io", 0),
                "net_throughput": row.get("net_throughput", 0),
                "latency_ms": row.get("latency_ms", 0),
                "error_rate": row.get("error_rate", 0),
            }

            # Check if we're in pre-anomaly window (5 rows before anomaly)
            upcoming = server_df.loc[idx:idx+5, "anomaly_label"] if idx + 5 < len(server_df) else pd.Series()
            is_pre_anomaly = not is_anomaly and upcoming.any()

            if is_anomaly:
                # High frequency error/critical logs during anomalies
                n_logs = random.randint(2, 5)
                for _ in range(n_logs):
                    level = random.choices(["ERROR", "CRITICAL", "WARN"], weights=[0.5, 0.3, 0.2])[0]
                    template = random.choice(TEMPLATES[level])
                    jitter = timedelta(seconds=random.randint(0, 55))
                    logs.append({
                        "timestamp": (ts + jitter).isoformat() if isinstance(ts, datetime) else str(ts),
                        "server_id": server_id,
                        "service": random.choice(SERVICES),
                        "level": level,
                        "message": _fill_template(template, server_id, metric_vals),
                    })
            elif is_pre_anomaly:
                # Elevated warn logs before anomalies
                if random.random() < 0.6:
                    level = random.choices(["WARN", "INFO"], weights=[0.7, 0.3])[0]
                    template = random.choice(TEMPLATES[level])
                    jitter = timedelta(seconds=random.randint(0, 55))
                    logs.append({
                        "timestamp": (ts + jitter).isoformat() if isinstance(ts, datetime) else str(ts),
                        "server_id": server_id,
                        "service": random.choice(SERVICES),
                        "level": level,
                        "message": _fill_template(template, server_id, metric_vals),
                    })
            else:
                # Normal periods: sparse INFO/DEBUG
                if random.random() < 0.05:  # ~5% of normal timestamps get a log
                    level = random.choices(["INFO", "DEBUG"], weights=[0.7, 0.3])[0]
                    template = random.choice(TEMPLATES[level])
                    jitter = timedelta(seconds=random.randint(0, 55))
                    logs.append({
                        "timestamp": (ts + jitter).isoformat() if isinstance(ts, datetime) else str(ts),
                        "server_id": server_id,
                        "service": random.choice(SERVICES),
                        "level": level,
                        "message": _fill_template(template, server_id, metric_vals),
                    })

    return logs


def main():
    print("Sentinel AI — Log Augmenter")
    print("=" * 60)
    print("NOTE: Generating synthetic logs aligned to real anomaly labels.")
    print("Metrics are real (PSM/SMD/NAB); only text logs are augmented.\n")

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    random.seed(42)
    np.random.seed(42)

    total_logs = 0

    for source in ["psm", "smd", "nab", "combined"]:
        metrics_dir = PROCESSED_DIR / "metrics" / source
        if not metrics_dir.exists():
            continue

        print(f"Processing {source}...")
        all_logs = []

        for split in ["train", "test", "val"]:
            parquet_path = metrics_dir / f"{split}.parquet"
            if not parquet_path.exists():
                continue

            df = pd.read_parquet(parquet_path)
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            logs = generate_logs_for_metrics(df)
            all_logs.extend(logs)
            print(f"  {split}: generated {len(logs):,} log entries")

        # Write logs as JSONL
        out_path = LOGS_DIR / f"{source}_logs.jsonl"
        with open(out_path, "w") as f:
            for log in sorted(all_logs, key=lambda x: x["timestamp"]):
                f.write(json.dumps(log) + "\n")

        total_logs += len(all_logs)
        print(f"  Total for {source}: {len(all_logs):,} logs → {out_path.name}")

    # Also create sample logs
    sample_dir = BASE_DIR / "sample"
    sample_parquet = sample_dir / "sample_metrics.parquet"
    if sample_parquet.exists():
        print("\nGenerating sample logs...")
        df = pd.read_parquet(sample_parquet)
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        logs = generate_logs_for_metrics(df)
        out_path = sample_dir / "sample_logs.jsonl"
        with open(out_path, "w") as f:
            for log in sorted(logs, key=lambda x: x["timestamp"]):
                f.write(json.dumps(log) + "\n")
        total_logs += len(logs)
        print(f"  Sample logs: {len(logs):,} entries")

    print(f"\nLog augmentation complete! Total: {total_logs:,} log entries")
    print(f"Output in {LOGS_DIR}/")


if __name__ == "__main__":
    main()
