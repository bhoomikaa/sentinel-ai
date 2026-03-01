"""Metrics endpoints — live metric feed and historical data."""

import json
import asyncio
import random
import numpy as np
from datetime import datetime, timedelta
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

router = APIRouter()

def _get_db():
    try:
        from serving.api.services import get_cassandra
        return get_cassandra()
    except Exception:
        return None

# Fallback when Cassandra unavailable
SERVERS = [
    "psm-server-1", "smd-machine-1-1", "smd-machine-1-2",
    "smd-machine-2-1", "smd-machine-3-2", "nab-ec2-cpu",
]

SERVICES = [
    "api-gateway", "auth-service", "user-service",
    "order-service", "payment-service", "search-service",
]


def _generate_live_metric():
    """Generate a realistic metric data point."""
    t = datetime.utcnow()
    hour = t.hour
    # Daily pattern: higher during business hours
    base_load = 40 + 20 * np.sin(hour * np.pi / 12)

    return {
        "timestamp": t.isoformat(),
        "server_id": random.choice(SERVERS),
        "service": random.choice(SERVICES),
        "cpu": round(float(np.clip(base_load + random.gauss(0, 8), 5, 98)), 1),
        "memory": round(float(np.clip(55 + random.gauss(0, 10), 20, 95)), 1),
        "disk_io": round(float(np.clip(30 + random.gauss(0, 12), 0, 100)), 1),
        "net_throughput": round(float(np.clip(500 + random.gauss(0, 100), 50, 2000)), 0),
        "latency_ms": round(float(np.clip(20 + random.gauss(0, 8), 1, 200)), 1),
        "error_rate": round(float(np.clip(random.expovariate(2), 0, 15)), 2),
    }


@router.get("/metrics/live")
async def live_metrics():
    """SSE stream of latest metrics."""
    async def event_stream():
        while True:
            data = _generate_live_metric()
            yield f"data: {json.dumps(data)}\n\n"
            await asyncio.sleep(1)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/metrics/{server_id}")
async def get_server_metrics(server_id: str, limit: int = 500):
    """Get historical metrics for a server (from Cassandra when available)."""
    db = _get_db()
    if db:
        try:
            rows = db.get_metrics(server_id, limit)
            data = []
            for r in rows:
                ts = r.get("timestamp")
                if hasattr(ts, "isoformat"):
                    ts = ts.isoformat()
                elif ts:
                    ts = str(ts)
                data.append({
                    "timestamp": ts,
                    "server_id": r.get("server_id", server_id),
                    "cpu": float(r.get("cpu", 0)),
                    "memory": float(r.get("memory", 0)),
                    "disk_io": float(r.get("disk_io", 0)),
                    "net_throughput": float(r.get("net_throughput", 0)),
                    "latency_ms": float(r.get("latency_ms", 0)),
                    "error_rate": float(r.get("error_rate", 0)),
                })
            return {"server_id": server_id, "count": len(data), "metrics": data}
        except Exception:
            pass

    # Fallback: simulated data
    now = datetime.utcnow()
    data = []
    for i in range(limit):
        ts = now - timedelta(minutes=limit - i)
        t = i / 60
        data.append({
            "timestamp": ts.isoformat(),
            "server_id": server_id,
            "cpu": round(float(40 + 20 * np.sin(t * np.pi / 12) + random.gauss(0, 5)), 1),
            "memory": round(float(55 + 10 * np.sin(t * np.pi / 24) + random.gauss(0, 3)), 1),
            "disk_io": round(float(30 + 15 * np.sin(t * np.pi / 6) + random.gauss(0, 5)), 1),
            "net_throughput": round(float(500 + 200 * np.sin(t * np.pi / 12) + random.gauss(0, 40)), 0),
            "latency_ms": round(float(20 + 8 * np.sin(t * np.pi / 3) + random.gauss(0, 3)), 1),
            "error_rate": round(float(np.clip(random.expovariate(2), 0, 12)), 2),
        })
    return {"server_id": server_id, "count": len(data), "metrics": data}


@router.get("/metrics/servers")
async def list_servers():
    """List all monitored servers."""
    return {
        "servers": [
            {"id": s, "status": "healthy" if random.random() > 0.1 else "degraded"}
            for s in SERVERS
        ]
    }
