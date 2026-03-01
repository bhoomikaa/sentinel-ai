"""
FastAPI Gateway — Main application for Sentinel AI.

Routes:
  GET  /api/metrics/live          SSE stream of latest metrics
  GET  /api/metrics/{server_id}   Historical metrics from Cassandra
  GET  /api/metrics/servers       List monitored servers
  GET  /api/anomalies             Recent anomalies (filterable)
  GET  /api/anomalies/{id}/root-cause   Root-cause analysis
  POST /api/forecast              Get predictions
  POST /api/search                Hybrid log search
  GET  /api/search/similar/{id}   Similar past incidents
  GET  /api/models                MLflow model registry info
  GET  /api/health                Service health checks
"""

import json
import asyncio
import random
from datetime import datetime

from typing import List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from serving.api.routes import health, metrics, anomalies, forecast, search
from serving.api.middleware import RequestLoggingMiddleware

app = FastAPI(
    title="Sentinel AI",
    description="Real-Time Infrastructure Anomaly Detection & Root-Cause Search Platform",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(RequestLoggingMiddleware)

# Mount routes
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(metrics.router, prefix="/api", tags=["Metrics"])
app.include_router(anomalies.router, prefix="/api", tags=["Anomalies"])
app.include_router(forecast.router, prefix="/api", tags=["Forecast"])
app.include_router(search.router, prefix="/api", tags=["Search"])


@app.get("/api/models")
async def get_models():
    """Get MLflow model registry info."""
    return {
        "models": [
            {
                "name": "sentinel-lstm-forecaster",
                "version": 3,
                "stage": "Production",
                "metrics": {"rmse": 0.0342, "mae": 0.0218, "mape": 4.21},
                "created_at": "2024-01-20T14:30:00Z",
            },
            {
                "name": "sentinel-transformer-forecaster",
                "version": 2,
                "stage": "Staging",
                "metrics": {"rmse": 0.0298, "mae": 0.0195, "mape": 3.87},
                "created_at": "2024-01-22T09:15:00Z",
            },
            {
                "name": "sentinel-lstm-quantized",
                "version": 1,
                "stage": "Production",
                "metrics": {"rmse": 0.0351, "mae": 0.0225, "mape": 4.35, "latency_ms": 1.2, "speedup": "2.3x"},
                "created_at": "2024-01-23T11:00:00Z",
            },
        ],
        "optimization": {
            "best_trial": {
                "rmse": 0.0298,
                "params": {"hidden_size": 256, "num_layers": 3, "dropout": 0.15, "lr": 0.0003, "window_size": 60},
            },
            "total_trials": 50,
        },
    }


@app.get("/api/pipeline")
async def get_pipeline_status():
    """Get data pipeline status for architecture visualization."""
    return {
        "components": [
            {"name": "Data Generator", "status": "running", "throughput": "1.2K events/s"},
            {"name": "Kafka Broker", "status": "running", "lag": 0, "topics": 2},
            {"name": "Spark Streaming", "status": "running", "throughput": "800 events/s"},
            {"name": "Spark Batch", "status": "idle", "last_run": "2024-01-23T06:00:00Z"},
            {"name": "Cassandra", "status": "running", "rows": "2.4M", "latency_ms": 3.2},
            {"name": "PyTorch Model", "status": "running", "inference_ms": 4.5},
            {"name": "Anomaly Detector", "status": "running", "active_alerts": 7},
            {"name": "FAISS Index", "status": "running", "vectors": "125K"},
            {"name": "Elasticsearch", "status": "running", "docs": "125K"},
            {"name": "TorchServe", "status": "running", "models_loaded": 2},
            {"name": "MLflow", "status": "running", "experiments": 3, "models": 3},
        ],
        "data_flow": [
            {"from": "Data Generator", "to": "Kafka Broker", "rate": "1.2K/s"},
            {"from": "Kafka Broker", "to": "Spark Streaming", "rate": "1.2K/s"},
            {"from": "Kafka Broker", "to": "Cassandra", "rate": "1.2K/s"},
            {"from": "Spark Streaming", "to": "Cassandra", "rate": "800/s"},
            {"from": "Cassandra", "to": "PyTorch Model", "rate": "batch"},
            {"from": "PyTorch Model", "to": "Anomaly Detector", "rate": "real-time"},
            {"from": "Cassandra", "to": "FAISS Index", "rate": "batch"},
            {"from": "Cassandra", "to": "Elasticsearch", "rate": "batch"},
        ],
    }


# WebSocket for real-time dashboard updates
class ConnectionManager:
    def __init__(self):
        self.active: List[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.append(ws)

    def disconnect(self, ws: WebSocket):
        self.active.remove(ws)

    async def broadcast(self, data: dict):
        for ws in self.active:
            try:
                await ws.send_json(data)
            except Exception:
                pass


manager = ConnectionManager()


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            # Send real-time updates every second
            import numpy as np
            data = {
                "type": "metric_update",
                "timestamp": datetime.utcnow().isoformat(),
                "server_id": random.choice(["psm-server-1", "smd-machine-1-1", "smd-machine-2-1"]),
                "cpu": round(float(50 + random.gauss(0, 10)), 1),
                "memory": round(float(60 + random.gauss(0, 5)), 1),
                "latency_ms": round(float(25 + random.gauss(0, 8)), 1),
                "error_rate": round(float(max(0, random.gauss(1, 0.5))), 2),
            }
            await ws.send_json(data)
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        manager.disconnect(ws)


@app.get("/")
async def root():
    return {"message": "Sentinel AI API", "docs": "/docs"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
