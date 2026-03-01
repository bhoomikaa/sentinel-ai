"""Forecast endpoint."""

import random
import numpy as np
from datetime import datetime, timedelta
from fastapi import APIRouter
from data.schemas import ForecastRequest, ForecastResponse

router = APIRouter()


@router.post("/forecast", response_model=ForecastResponse)
async def get_forecast(request: ForecastRequest):
    """Get predictions for a server/metric."""
    now = datetime.utcnow()
    timestamps = [(now + timedelta(minutes=i * 5)).isoformat() for i in range(request.horizon)]

    # Generate realistic forecast (in production, calls TorchServe)
    t = np.arange(request.horizon)
    base = 45 + 15 * np.sin(t * np.pi / 12)
    noise = np.random.randn(request.horizon) * 3
    predicted = (base + noise).tolist()
    uncertainty = np.abs(np.random.randn(request.horizon) * 5) + 2

    return ForecastResponse(
        server_id=request.server_id,
        metric=request.metric,
        timestamps=timestamps,
        predicted=[round(p, 2) for p in predicted],
        lower_bound=[round(p - u, 2) for p, u in zip(predicted, uncertainty)],
        upper_bound=[round(p + u, 2) for p, u in zip(predicted, uncertainty)],
    )
