"""
Data access layer — tries Cassandra/FAISS/ES, falls back to simulated data.
"""

import os

_cassandra_client = None
_faiss_engine = None
_es_engine = None


def get_cassandra():
    """Lazy-init Cassandra client. Returns None if unavailable."""
    global _cassandra_client
    if _cassandra_client is not None:
        return _cassandra_client
    try:
        from storage.cassandra_client import CassandraClient
        client = CassandraClient(
            hosts=[os.getenv("CASSANDRA_HOST", "localhost")],
            port=int(os.getenv("CASSANDRA_PORT", "9042")),
        )
        client.connect()
        _cassandra_client = client
        return client
    except Exception:
        return None


def get_faiss_search():
    """Lazy-init FAISS search. Returns None if unavailable."""
    global _faiss_engine
    if _faiss_engine is not None:
        return _faiss_engine
    try:
        from search.faiss_search import FAISSSearchEngine  # noqa: F401
        engine = FAISSSearchEngine()
        engine.load()
        _faiss_engine = engine
        return engine
    except Exception:
        return None


def get_elasticsearch():
    """Lazy-init Elasticsearch. Returns None if unavailable."""
    global _es_engine
    if _es_engine is not None:
        return _es_engine
    try:
        from search.elastic_search import ElasticSearchEngine  # noqa: F401
        engine = ElasticSearchEngine()
        _es_engine = engine
        return engine
    except Exception:
        return None


def get_hybrid_search():
    """Get hybrid ranker if both FAISS and ES available (when run with full deps)."""
    faiss = get_faiss_search()
    es = get_elasticsearch()
    if faiss and es:
        try:
            from search.hybrid_ranker import HybridRanker  # noqa: F401
            return HybridRanker(faiss, es)
        except Exception:
            pass
    return None
