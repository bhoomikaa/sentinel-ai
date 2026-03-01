"""
Log message embedding using sentence-transformers.

Uses all-MiniLM-L6-v2 (small, fast, good quality) for embedding log messages
into vector representations for semantic search via FAISS.
"""

import json
import numpy as np
from pathlib import Path

try:
    from sentence_transformers import SentenceTransformer
    HAS_ST = True
except ImportError:
    HAS_ST = False

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIM = 384  # Output dimension for all-MiniLM-L6-v2

CACHE_DIR = Path(__file__).parent.parent.parent / "data" / "processed" / "embeddings"


class LogEmbedder:
    """Embed log messages using sentence-transformers."""

    def __init__(self, model_name: str = MODEL_NAME):
        if not HAS_ST:
            raise ImportError("sentence-transformers required: pip install sentence-transformers")
        self.model = SentenceTransformer(model_name)
        self.dim = EMBEDDING_DIM

    def embed_single(self, text: str) -> np.ndarray:
        """Embed a single log message."""
        return self.model.encode(text, normalize_embeddings=True)

    def embed_batch(self, texts: list[str], batch_size: int = 256) -> np.ndarray:
        """Embed a batch of log messages efficiently."""
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            normalize_embeddings=True,
            show_progress_bar=True,
        )
        return embeddings

    def embed_log_file(
        self,
        log_path: Path,
        output_path: Path | None = None,
        batch_size: int = 256,
    ) -> tuple[np.ndarray, list[dict]]:
        """
        Embed all log messages from a JSONL file.

        Returns:
            embeddings: numpy array [n_logs, embedding_dim]
            metadata: list of dicts with log metadata
        """
        messages = []
        metadata = []

        with open(log_path) as f:
            for i, line in enumerate(f):
                entry = json.loads(line.strip())
                messages.append(entry["message"])
                metadata.append({
                    "id": i,
                    "timestamp": entry.get("timestamp", ""),
                    "server_id": entry.get("server_id", ""),
                    "service": entry.get("service", ""),
                    "level": entry.get("level", ""),
                    "message": entry["message"],
                })

        print(f"Embedding {len(messages)} log messages...")
        embeddings = self.embed_batch(messages, batch_size)

        if output_path:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            np.save(output_path.with_suffix(".npy"), embeddings)
            with open(output_path.with_suffix(".meta.json"), "w") as f:
                json.dump(metadata, f)
            print(f"Saved embeddings to {output_path}")

        return embeddings, metadata
