"""
Hybrid search using Reciprocal Rank Fusion (RRF).

Combines FAISS semantic results + Elasticsearch keyword results
into a unified ranked list.

RRF_score(doc) = Σ 1/(k + rank_i(doc))
"""

from search.config import RRF_K, SEMANTIC_WEIGHT, KEYWORD_WEIGHT


class HybridRanker:
    """Reciprocal Rank Fusion combining semantic and keyword search."""

    def __init__(
        self,
        faiss_engine=None,
        elastic_engine=None,
        rrf_k: int = RRF_K,
        semantic_weight: float = SEMANTIC_WEIGHT,
        keyword_weight: float = KEYWORD_WEIGHT,
    ):
        self.faiss_engine = faiss_engine
        self.elastic_engine = elastic_engine
        self.rrf_k = rrf_k
        self.semantic_weight = semantic_weight
        self.keyword_weight = keyword_weight

    def search(
        self,
        query: str,
        top_k: int = 20,
        mode: str = "hybrid",
        filters: dict | None = None,
    ) -> list[dict]:
        """
        Search using specified mode.

        Args:
            query: Search query
            top_k: Number of results
            mode: "hybrid", "semantic", or "keyword"
            filters: Optional filters

        Returns:
            Ranked list of results
        """
        if mode == "semantic":
            return self._semantic_search(query, top_k, filters)
        elif mode == "keyword":
            return self._keyword_search(query, top_k, filters)
        else:
            return self._hybrid_search(query, top_k, filters)

    def _semantic_search(self, query: str, top_k: int, filters: dict | None) -> list[dict]:
        if not self.faiss_engine:
            return []
        return self.faiss_engine.search(query, top_k, filters)

    def _keyword_search(self, query: str, top_k: int, filters: dict | None) -> list[dict]:
        if not self.elastic_engine:
            return []
        return self.elastic_engine.search(query, top_k, filters)

    def _hybrid_search(self, query: str, top_k: int, filters: dict | None) -> list[dict]:
        """Combine semantic and keyword results using RRF."""
        semantic_results = self._semantic_search(query, top_k * 2, filters)
        keyword_results = self._keyword_search(query, top_k * 2, filters)

        # Build RRF scores
        doc_scores: dict[str, float] = {}
        doc_data: dict[str, dict] = {}

        # Score semantic results
        for rank, result in enumerate(semantic_results):
            doc_id = self._doc_key(result)
            rrf_score = self.semantic_weight / (self.rrf_k + rank + 1)
            doc_scores[doc_id] = doc_scores.get(doc_id, 0) + rrf_score
            doc_data[doc_id] = result

        # Score keyword results
        for rank, result in enumerate(keyword_results):
            doc_id = self._doc_key(result)
            rrf_score = self.keyword_weight / (self.rrf_k + rank + 1)
            doc_scores[doc_id] = doc_scores.get(doc_id, 0) + rrf_score
            if doc_id not in doc_data:
                doc_data[doc_id] = result

        # Sort by combined RRF score
        ranked = sorted(doc_scores.items(), key=lambda x: x[1], reverse=True)

        results = []
        for doc_id, score in ranked[:top_k]:
            entry = doc_data[doc_id].copy()
            entry["score"] = score
            entry["source"] = "hybrid"
            results.append(entry)

        return results

    @staticmethod
    def _doc_key(result: dict) -> str:
        """Create a unique key for a document to deduplicate."""
        return f"{result.get('server_id', '')}_{result.get('timestamp', '')}_{result.get('message', '')[:50]}"
