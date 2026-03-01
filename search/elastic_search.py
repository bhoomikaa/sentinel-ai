"""Keyword search via Elasticsearch."""

import json
import os
from pathlib import Path

try:
    from elasticsearch import Elasticsearch
    HAS_ES = True
except ImportError:
    HAS_ES = False

from search.config import ELASTICSEARCH_HOST, ELASTICSEARCH_PORT, ELASTICSEARCH_INDEX


class ElasticSearchEngine:
    """Keyword search over log messages using Elasticsearch."""

    def __init__(self):
        if not HAS_ES:
            raise ImportError("elasticsearch required: pip install elasticsearch")
        self.es = Elasticsearch(
            f"http://{ELASTICSEARCH_HOST}:{ELASTICSEARCH_PORT}",
            verify_certs=False,
            request_timeout=30,
        )
        self.index_name = ELASTICSEARCH_INDEX

    def create_index(self):
        """Create the Elasticsearch index with proper mappings."""
        mapping = {
            "mappings": {
                "properties": {
                    "timestamp": {"type": "date"},
                    "server_id": {"type": "keyword"},
                    "service": {"type": "keyword"},
                    "level": {"type": "keyword"},
                    "message": {
                        "type": "text",
                        "analyzer": "standard",
                        "fields": {
                            "keyword": {"type": "keyword", "ignore_above": 512}
                        },
                    },
                }
            },
            "settings": {
                "number_of_shards": 1,
                "number_of_replicas": 0,
            },
        }

        if not self.es.indices.exists(index=self.index_name):
            self.es.indices.create(index=self.index_name, body=mapping)
            print(f"Created index: {self.index_name}")

    def index_logs(self, log_path: Path, batch_size: int = 500):
        """Index log messages from a JSONL file into Elasticsearch."""
        self.create_index()

        actions = []
        count = 0

        with open(log_path) as f:
            for line in f:
                entry = json.loads(line.strip())
                actions.append({"index": {"_index": self.index_name}})
                actions.append(entry)
                count += 1

                if len(actions) >= batch_size * 2:
                    self.es.bulk(body=actions)
                    actions = []
                    if count % 5000 == 0:
                        print(f"  Indexed {count:,} logs...")

        if actions:
            self.es.bulk(body=actions)

        self.es.indices.refresh(index=self.index_name)
        print(f"  Indexed {count:,} total logs into {self.index_name}")

    def search(self, query: str, top_k: int = 20, filters: dict | None = None) -> list[dict]:
        """
        Keyword search using BM25.

        Args:
            query: Search query string
            top_k: Number of results
            filters: Optional filters (service, level, time_range)

        Returns:
            List of results with score and metadata
        """
        # Build query
        must = [{"match": {"message": query}}]
        filter_clauses = []

        if filters:
            if "service" in filters:
                filter_clauses.append({"term": {"service": filters["service"]}})
            if "level" in filters:
                filter_clauses.append({"term": {"level": filters["level"]}})
            if "time_range" in filters:
                filter_clauses.append({
                    "range": {
                        "timestamp": {
                            "gte": filters["time_range"].get("start"),
                            "lte": filters["time_range"].get("end"),
                        }
                    }
                })

        body = {
            "query": {
                "bool": {
                    "must": must,
                    "filter": filter_clauses,
                }
            },
            "size": top_k,
        }

        response = self.es.search(index=self.index_name, body=body)

        results = []
        for hit in response["hits"]["hits"]:
            src = hit["_source"]
            results.append({
                "log_id": hit["_id"],
                "timestamp": src.get("timestamp", ""),
                "server_id": src.get("server_id", ""),
                "service": src.get("service", ""),
                "level": src.get("level", ""),
                "message": src.get("message", ""),
                "score": float(hit["_score"]),
                "source": "keyword",
            })

        return results
