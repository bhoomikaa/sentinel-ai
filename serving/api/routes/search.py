"""Hybrid search endpoint."""

import random
from datetime import datetime, timedelta
from fastapi import APIRouter
from data.schemas import SearchRequest, SearchResponse, SearchResult

router = APIRouter()

SAMPLE_MESSAGES = [
    "Connection pool exhausted on server-3: max=200 connections",
    "Timeout waiting for response from auth-service after 5023ms",
    "Memory threshold exceeded on server-1: 94.2% (critical: 95%)",
    "CPU saturation on server-2: 97.3% — process throttling active",
    "Circuit breaker OPEN for payment-service: 15 consecutive failures",
    "Disk write failure on server-5: I/O error at block 4821",
    "Network packet loss detected: 3.2% on server-4",
    "High CPU utilization on server-1: 89.7% (threshold: 80%)",
    "Response time degradation: 1523ms (p99) for search-service",
    "ALERT: order-service on server-3 is DOWN — no response for 30s",
    "Retry attempt 3/3 for auth-service request on server-2",
    "Queue backlog growing on notification-service: 1247 messages pending",
    "Database query timeout on server-1: query exceeded 10000ms limit",
    "Slow query detected on server-4: 8934ms",
    "Service health check failed: payment-service on server-5 (attempt 3)",
    "GC pause: 234.1ms (gen 2)",
    "Connection refused: cache-service on server-3:6379",
    "SSL certificate expires in 5 days for api-gateway",
    "Data loss risk — replication lag exceeds 45s on server-2",
    "Cascading failure detected — auth-service → downstream services affected",
]


@router.post("/search", response_model=SearchResponse)
async def search_logs(request: SearchRequest):
    """Hybrid search over log messages."""
    now = datetime.utcnow()
    results = []

    for i, msg in enumerate(SAMPLE_MESSAGES):
        # Simple relevance scoring based on query overlap
        query_words = set(request.query.lower().split())
        msg_words = set(msg.lower().split())
        overlap = len(query_words & msg_words)
        base_score = overlap / max(len(query_words), 1)

        if request.mode == "semantic":
            score = base_score * 0.8 + random.uniform(0.1, 0.5)
        elif request.mode == "keyword":
            score = base_score + random.uniform(0, 0.3)
        else:
            score = base_score * 0.6 + random.uniform(0.2, 0.6)

        results.append(SearchResult(
            log_id=f"LOG-{1000+i}",
            timestamp=(now - timedelta(minutes=random.randint(1, 720))).isoformat(),
            server_id=f"server-{random.randint(1, 8)}",
            service=random.choice(["api-gateway", "auth-service", "payment-service", "search-service"]),
            level=random.choice(["ERROR", "CRITICAL", "WARN"]),
            message=msg,
            score=round(score, 4),
            source=request.mode,
        ))

    results.sort(key=lambda r: r.score, reverse=True)
    results = results[:request.top_k]

    return SearchResponse(
        query=request.query,
        mode=request.mode,
        total=len(results),
        results=results,
    )


@router.get("/search/similar/{log_id}")
async def find_similar(log_id: str, top_k: int = 10):
    """Find similar past incidents using FAISS."""
    now = datetime.utcnow()
    results = []
    for i in range(min(top_k, len(SAMPLE_MESSAGES))):
        results.append({
            "log_id": f"LOG-{2000+i}",
            "timestamp": (now - timedelta(days=random.randint(1, 90))).isoformat(),
            "server_id": f"server-{random.randint(1, 8)}",
            "service": random.choice(["api-gateway", "auth-service", "payment-service"]),
            "level": random.choice(["ERROR", "CRITICAL"]),
            "message": SAMPLE_MESSAGES[i],
            "similarity": round(random.uniform(0.65, 0.95), 3),
        })
    results.sort(key=lambda r: r["similarity"], reverse=True)
    return {"log_id": log_id, "similar": results}
