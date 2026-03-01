"""Feature store abstraction over Cassandra for Sentinel AI."""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from storage.cassandra_client import CassandraClient


class FeatureStore:
    """High-level feature store built on Cassandra."""

    def __init__(self, client: CassandraClient | None = None):
        self.client = client or CassandraClient()
        self._connected = False

    def connect(self):
        if not self._connected:
            self.client.connect()
            self._connected = True
        return self

    def store_features(self, server_id: str, features: dict[str, list[tuple[datetime, float]]]):
        """
        Store computed features for a server.

        Args:
            server_id: Server identifier
            features: Dict of feature_name -> list of (timestamp, value) tuples
        """
        for feature_name, values in features.items():
            for ts, val in values:
                self.client.insert_feature(server_id, feature_name, ts, val)

    def get_feature_matrix(
        self,
        server_id: str,
        feature_names: list[str],
        limit: int = 500,
    ) -> pd.DataFrame:
        """
        Get a feature matrix (timestamp x features) for a server.

        Returns a DataFrame with timestamp index and feature columns.
        """
        frames = {}
        for fname in feature_names:
            rows = self.client.get_features(server_id, fname, limit)
            if rows:
                series = pd.Series(
                    {r["timestamp"]: r["value"] for r in rows},
                    name=fname,
                )
                frames[fname] = series

        if not frames:
            return pd.DataFrame()

        df = pd.DataFrame(frames)
        df.index.name = "timestamp"
        df = df.sort_index()
        return df

    def get_latest_metrics(self, server_id: str, n_points: int = 100) -> pd.DataFrame:
        """Get latest raw metrics as a DataFrame."""
        rows = self.client.get_metrics(server_id, limit=n_points)
        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows)
        df = df.sort_values("timestamp")
        return df

    def close(self):
        self.client.close()
        self._connected = False
