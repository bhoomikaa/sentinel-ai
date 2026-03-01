"""Cassandra read/write helpers for Sentinel AI."""

import os
from datetime import datetime
from cassandra.cluster import Cluster
from cassandra.policies import DCAwareRoundRobinPolicy
from cassandra.query import BatchStatement, SimpleStatement


class CassandraClient:
    def __init__(
        self,
        hosts: list[str] | None = None,
        port: int | None = None,
        keyspace: str = "sentinel",
    ):
        self.hosts = hosts or [os.getenv("CASSANDRA_HOST", "localhost")]
        self.port = port or int(os.getenv("CASSANDRA_PORT", "9042"))
        self.keyspace = keyspace
        self.cluster = None
        self.session = None

    def connect(self):
        """Connect to Cassandra cluster."""
        self.cluster = Cluster(
            self.hosts,
            port=self.port,
            load_balancing_policy=DCAwareRoundRobinPolicy(local_dc="datacenter1"),
        )
        self.session = self.cluster.connect()
        # Ensure keyspace exists
        self.session.execute(
            f"CREATE KEYSPACE IF NOT EXISTS {self.keyspace} "
            "WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1}"
        )
        self.session.set_keyspace(self.keyspace)
        self._prepare_statements()
        return self

    def _prepare_statements(self):
        """Prepare CQL statements for performance."""
        self._insert_metric = self.session.prepare(
            "INSERT INTO raw_metrics "
            "(server_id, timestamp, source_dataset, cpu, memory, disk_io, "
            "net_throughput, latency_ms, error_rate, anomaly_label) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
        )
        self._insert_log = self.session.prepare(
            "INSERT INTO raw_logs "
            "(service, timestamp, server_id, level, message) "
            "VALUES (?, ?, ?, ?, ?)"
        )
        self._insert_feature = self.session.prepare(
            "INSERT INTO features "
            "(server_id, feature_name, timestamp, value) "
            "VALUES (?, ?, ?, ?)"
        )
        self._insert_anomaly = self.session.prepare(
            "INSERT INTO anomalies "
            "(service, detected_at, server_id, metric, severity, score, "
            "predicted, actual, description) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
        )

    def insert_metric(self, event: dict):
        """Insert a single metric event."""
        ts = event["timestamp"]
        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts)
        self.session.execute(self._insert_metric, (
            event["server_id"], ts, event.get("source_dataset", ""),
            float(event.get("cpu", 0)), float(event.get("memory", 0)),
            float(event.get("disk_io", 0)), float(event.get("net_throughput", 0)),
            float(event.get("latency_ms", 0)), float(event.get("error_rate", 0)),
            int(event.get("anomaly_label", 0)),
        ))

    def insert_metrics_batch(self, events: list[dict]):
        """Insert a batch of metric events."""
        batch = BatchStatement()
        for event in events:
            ts = event["timestamp"]
            if isinstance(ts, str):
                ts = datetime.fromisoformat(ts)
            batch.add(self._insert_metric, (
                event["server_id"], ts, event.get("source_dataset", ""),
                float(event.get("cpu", 0)), float(event.get("memory", 0)),
                float(event.get("disk_io", 0)), float(event.get("net_throughput", 0)),
                float(event.get("latency_ms", 0)), float(event.get("error_rate", 0)),
                int(event.get("anomaly_label", 0)),
            ))
        self.session.execute(batch)

    def insert_log(self, event: dict):
        """Insert a single log event."""
        ts = event["timestamp"]
        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts)
        self.session.execute(self._insert_log, (
            event["service"], ts, event["server_id"],
            event["level"], event["message"],
        ))

    def insert_logs_batch(self, events: list[dict]):
        """Insert a batch of log events."""
        batch = BatchStatement()
        for event in events:
            ts = event["timestamp"]
            if isinstance(ts, str):
                ts = datetime.fromisoformat(ts)
            batch.add(self._insert_log, (
                event["service"], ts, event["server_id"],
                event["level"], event["message"],
            ))
        self.session.execute(batch)

    def insert_feature(self, server_id: str, feature_name: str, timestamp: datetime, value: float):
        """Insert a computed feature."""
        self.session.execute(self._insert_feature, (server_id, feature_name, timestamp, value))

    def insert_anomaly(self, anomaly: dict):
        """Insert a detected anomaly."""
        ts = anomaly["detected_at"]
        if isinstance(ts, str):
            ts = datetime.fromisoformat(ts)
        self.session.execute(self._insert_anomaly, (
            anomaly["service"], ts, anomaly["server_id"],
            anomaly["metric"], anomaly["severity"], float(anomaly["score"]),
            float(anomaly["predicted"]), float(anomaly["actual"]),
            anomaly["description"],
        ))

    def get_metrics(self, server_id: str, limit: int = 1000) -> list[dict]:
        """Get recent metrics for a server."""
        rows = self.session.execute(
            f"SELECT * FROM raw_metrics WHERE server_id = %s LIMIT %s",
            (server_id, limit),
        )
        return [dict(row._asdict()) for row in rows]

    def get_logs(self, service: str, limit: int = 100) -> list[dict]:
        """Get recent logs for a service."""
        rows = self.session.execute(
            f"SELECT * FROM raw_logs WHERE service = %s LIMIT %s",
            (service, limit),
        )
        return [dict(row._asdict()) for row in rows]

    def get_anomalies(self, service: str | None = None, limit: int = 50) -> list[dict]:
        """Get recent anomalies, optionally filtered by service."""
        if service:
            rows = self.session.execute(
                "SELECT * FROM anomalies WHERE service = %s LIMIT %s",
                (service, limit),
            )
        else:
            # Query across all services (requires ALLOW FILTERING or multiple queries)
            rows = self.session.execute(
                f"SELECT * FROM anomalies LIMIT %s ALLOW FILTERING",
                (limit,),
            )
        return [dict(row._asdict()) for row in rows]

    def get_features(self, server_id: str, feature_name: str, limit: int = 500) -> list[dict]:
        """Get feature time series."""
        rows = self.session.execute(
            "SELECT * FROM features WHERE server_id = %s AND feature_name = %s LIMIT %s",
            (server_id, feature_name, limit),
        )
        return [dict(row._asdict()) for row in rows]

    def close(self):
        """Close cluster connection."""
        if self.cluster:
            self.cluster.shutdown()
