"""
Build FAISS index from log embeddings for vector similarity search.
"""

import json
import numpy as np
from pathlib import Path

try:
    import faiss
    HAS_FAISS = True
except ImportError:
    HAS_FAISS = False

from models.embeddings.log_embedder import LogEmbedder, EMBEDDING_DIM

INDEX_DIR = Path(__file__).parent.parent.parent / "data" / "processed" / "faiss_index"


class FAISSIndexBuilder:
    """Build and manage FAISS index for log embeddings."""

    def __init__(self, dim: int = EMBEDDING_DIM):
        if not HAS_FAISS:
            raise ImportError("faiss-cpu required: pip install faiss-cpu")
        self.dim = dim
        self.index = None
        self.metadata = []

    def build_from_embeddings(
        self,
        embeddings: np.ndarray,
        metadata: list[dict],
        use_ivf: bool = False,
        n_clusters: int = 100,
    ):
        """
        Build FAISS index from precomputed embeddings.

        Args:
            embeddings: [n, dim] normalized float32 array
            metadata: list of metadata dicts for each embedding
            use_ivf: Use IVF index for larger scale (>100k vectors)
            n_clusters: Number of IVF clusters
        """
        n = embeddings.shape[0]
        embeddings = embeddings.astype(np.float32)

        # Normalize for cosine similarity (use inner product)
        faiss.normalize_L2(embeddings)

        if use_ivf and n > n_clusters * 40:
            # IVF index for larger datasets
            quantizer = faiss.IndexFlatIP(self.dim)
            self.index = faiss.IndexIVFFlat(quantizer, self.dim, n_clusters, faiss.METRIC_INNER_PRODUCT)
            self.index.train(embeddings)
            self.index.add(embeddings)
            self.index.nprobe = min(10, n_clusters)
            print(f"Built IVF index: {n} vectors, {n_clusters} clusters")
        else:
            # Flat index (exact search, good for <100k vectors)
            self.index = faiss.IndexFlatIP(self.dim)
            self.index.add(embeddings)
            print(f"Built flat index: {n} vectors")

        self.metadata = metadata

    def build_from_logs(
        self,
        log_path: Path,
        embedder: LogEmbedder | None = None,
    ):
        """Build index directly from a JSONL log file."""
        embedder = embedder or LogEmbedder()
        embeddings, metadata = embedder.embed_log_file(log_path)
        self.build_from_embeddings(embeddings, metadata)

    def save(self, path: Path | None = None):
        """Save index and metadata to disk."""
        path = path or INDEX_DIR
        path.mkdir(parents=True, exist_ok=True)

        faiss.write_index(self.index, str(path / "logs.index"))
        with open(path / "logs_metadata.json", "w") as f:
            json.dump(self.metadata, f)
        print(f"Index saved to {path}")

    def load(self, path: Path | None = None):
        """Load index and metadata from disk."""
        path = path or INDEX_DIR
        self.index = faiss.read_index(str(path / "logs.index"))
        with open(path / "logs_metadata.json") as f:
            self.metadata = json.load(f)
        print(f"Loaded index: {self.index.ntotal} vectors")
        return self


def build_all_indices():
    """Build FAISS indices for all available log files."""
    logs_dir = Path(__file__).parent.parent.parent / "data" / "processed" / "logs"
    sample_dir = Path(__file__).parent.parent.parent / "data" / "sample"

    embedder = LogEmbedder()

    for log_file in list(logs_dir.glob("*.jsonl")) + list(sample_dir.glob("*.jsonl")):
        print(f"\nBuilding index for {log_file.name}...")
        builder = FAISSIndexBuilder()
        builder.build_from_logs(log_file, embedder)
        builder.save(INDEX_DIR / log_file.stem)


if __name__ == "__main__":
    build_all_indices()
