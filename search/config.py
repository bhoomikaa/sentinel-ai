"""Search configuration for FAISS and Elasticsearch."""

import os

ELASTICSEARCH_HOST = os.getenv("ELASTICSEARCH_HOST", "localhost")
ELASTICSEARCH_PORT = int(os.getenv("ELASTICSEARCH_PORT", "9200"))
ELASTICSEARCH_INDEX = os.getenv("ELASTICSEARCH_INDEX", "server-logs")

FAISS_INDEX_DIR = os.getenv("FAISS_INDEX_DIR", "data/processed/faiss_index")

# Hybrid search weights
SEMANTIC_WEIGHT = 0.6
KEYWORD_WEIGHT = 0.4
RRF_K = 60  # Reciprocal Rank Fusion constant
