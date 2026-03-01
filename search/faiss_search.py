"""Vector similarity search using FAISS."""

import json
import numpy as np
from pathlib import Path

try:
    import faiss
    HAS_FAISS = True
except ImportError:
    HAS_FAISS = False

from models.embeddings.log_embedder import LogEmbedder, EMBEDDING_DIM
from search.config import FAISS_INDEX_DIR


class FAISSSearchEngine:
    """Semantic search over log embeddings using FAISS."""

    def __init__(self, index_dir: str | Path | None = None):
        if not HAS_FAISS:
            raise ImportError("faiss-cpu required")
        self.index_dir = Path(index_dir or FAISS_INDEX_DIR)
        self.index = None
        self.metadata = []
        self.embedder = None

    def load(self, index_name: str = "combined_logs"):
        """Load FAISS index and metadata."""
        idx_path = self.index_dir / index_name / "logs.index"
        meta_path = self.index_dir / index_name / "logs_metadata.json"

        # Fallback to sample
        if not idx_path.exists():
            idx_path = self.index_dir / "sample_logs" / "logs.index"
            meta_path = self.index_dir / "sample_logs" / "logs_metadata.json"

        if not idx_path.exists():
            raise FileNotFoundError(f"No FAISS index found at {idx_path}")

        self.index = faiss.read_index(str(idx_path))
        with open(meta_path) as f:
            self.metadata = json.load(f)

        self.embedder = LogEmbedder()
        print(f"FAISS index loaded: {self.index.ntotal} vectors")
        return self

    def search(self, query: str, top_k: int = 20, filters: dict | None = None) -> list[dict]:
        """
        Search for similar log messages.

        Args:
            query: Natural language search query
            top_k: Number of results to return
            filters: Optional filters (service, level, time_range)

        Returns:
            List of results with score and metadata
        """
        if self.index is None:
            raise RuntimeError("Index not loaded. Call load() first.")

        # Embed query
        query_vec = self.embedder.embed_single(query).reshape(1, -1).astype(np.float32)
        faiss.normalize_L2(query_vec)

        # Search
        scores, indices = self.index.search(query_vec, min(top_k * 3, self.index.ntotal))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self.metadata):
                continue

            meta = self.metadata[idx]

            # Apply filters
            if filters:
                if "service" in filters and meta.get("service") != filters["service"]:
                    continue
                if "level" in filters and meta.get("level") != filters["level"]:
                    continue

            results.append({
                "log_id": str(meta.get("id", idx)),
                "timestamp": meta.get("timestamp", ""),
                "server_id": meta.get("server_id", ""),
                "service": meta.get("service", ""),
                "level": meta.get("level", ""),
                "message": meta.get("message", ""),
                "score": float(score),
                "source": "semantic",
            })

            if len(results) >= top_k:
                break

        return results
