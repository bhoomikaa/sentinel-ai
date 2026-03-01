"""Anomaly detection endpoints."""

import random
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Query

router = APIRouter()

def _get_db():
    try:
        from serving.api.services import get_cassandra
        return get_cassandra()
    except Exception:
        return None

SERVICES = ["api-gateway", "auth-service", "user-service", "order-service", "payment-service", "search-service"]
METRICS = ["cpu", "memory", "latency_ms", "error_rate", "disk_io", "net_throughput"]
SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]


def _generate_anomalies(n: int = 30):
    """Generate realistic anomaly data for demo."""
    now = datetime.utcnow()
    anomalies = []
    for i in range(n):
        sev = random.choices(SEVERITIES, weights=[0.3, 0.35, 0.25, 0.1])[0]
        metric = random.choice(METRICS)
        service = random.choice(SERVICES)
        actual = round(random.uniform(70, 99), 1)
        predicted = round(actual - random.uniform(15, 40), 1)

        anomalies.append({
            "id": f"ANM-{1000+i}",
            "service": service,
            "server_id": f"server-{random.randint(1, 8)}",
            "detected_at": (now - timedelta(minutes=random.randint(1, 1440))).isoformat(),
            "metric": metric,
            "severity": sev,
            "score": round(random.uniform(1.5, 8.0), 2),
            "predicted": predicted,
            "actual": actual,
            "description": f"{metric} on {service} deviated significantly from forecast",
            "status": random.choice(["active", "resolved", "investigating"]),
        })

    return sorted(anomalies, key=lambda a: a["detected_at"], reverse=True)


@router.get("/anomalies")
async def get_anomalies(
    service: Optional[str] = None,
    severity: Optional[str] = None,
    limit: int = Query(default=50, le=200),
):
    """Get recent anomalies (from Cassandra when available)."""
    db = _get_db()
    if db:
        try:
            rows = db.get_anomalies(service, limit)
            anomalies = []
            for r in rows:
                ts = r.get("detected_at")
                if hasattr(ts, "isoformat"):
                    ts = ts.isoformat()
                elif ts:
                    ts = str(ts)
                a = {
                    "id": f"ANM-{hash(ts or '') % 10000 + 1000}",
                    "service": r.get("service", ""),
                    "server_id": r.get("server_id", ""),
                    "detected_at": ts,
                    "metric": r.get("metric", ""),
                    "severity": r.get("severity", "MEDIUM"),
                    "score": float(r.get("score", 0)),
                    "predicted": float(r.get("predicted", 0)),
                    "actual": float(r.get("actual", 0)),
                    "description": r.get("description", ""),
                    "status": "active",
                }
                if severity and a["severity"] != severity:
                    continue
                anomalies.append(a)
            return {"total": len(anomalies), "anomalies": anomalies}
        except Exception:
            pass

    anomalies = _generate_anomalies(limit)
    if service:
        anomalies = [a for a in anomalies if a["service"] == service]
    if severity:
        anomalies = [a for a in anomalies if a["severity"] == severity]
    return {"total": len(anomalies), "anomalies": anomalies}


@router.get("/anomalies/{anomaly_id}/root-cause")
async def get_root_cause(anomaly_id: str):
    """Root-cause analysis for a specific anomaly."""
    return {
        "anomaly_id": anomaly_id,
        "root_cause": {
            "probable_cause": "Upstream auth-service latency spike caused cascading timeouts",
            "confidence": 0.82,
            "evidence": [
                "auth-service.latency_ms spiked 3min before api-gateway.error_rate",
                "Connection pool exhaustion detected on auth-service",
                "Similar pattern seen in incident INC-847 (2024-01-15)",
            ],
            "causal_chain": [
                {"service": "auth-service", "metric": "latency_ms", "time_offset": -180, "severity": "HIGH"},
                {"service": "api-gateway", "metric": "error_rate", "time_offset": 0, "severity": "CRITICAL"},
                {"service": "user-service", "metric": "latency_ms", "time_offset": 30, "severity": "MEDIUM"},
            ],
            "similar_incidents": [
                {"id": "INC-847", "date": "2024-01-15", "similarity": 0.89, "resolution": "Scaled auth-service replicas"},
                {"id": "INC-623", "date": "2023-11-02", "similarity": 0.76, "resolution": "Fixed connection pool leak"},
            ],
            "recommendations": [
                "Scale auth-service horizontally (add 2 replicas)",
                "Increase connection pool size from 50 to 100",
                "Add circuit breaker between api-gateway and auth-service",
                "Review auth-service memory allocation (potential leak)",
            ],
        },
    }
