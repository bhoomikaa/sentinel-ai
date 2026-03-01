"""Data schemas for Sentinel AI pipeline."""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum


class SourceDataset(str, Enum):
    PSM = "psm"
    SMD = "smd"
    NAB = "nab"


class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARN = "WARN"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RawMetric(BaseModel):
    """Schema for raw metric events from all datasets."""
    timestamp: datetime
    server_id: str
    source_dataset: SourceDataset
    cpu: float = 0.0
    memory: float = 0.0
    disk_io: float = 0.0
    net_throughput: float = 0.0
    latency_ms: float = 0.0
    error_rate: float = 0.0
    anomaly_label: int = 0  # 0=normal, 1=anomaly

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class RawLog(BaseModel):
    """Schema for log events (synthetic, aligned to real anomaly labels)."""
    timestamp: datetime
    server_id: str
    service: str
    level: LogLevel
    message: str

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


class Feature(BaseModel):
    """Schema for computed features."""
    server_id: str
    timestamp: datetime
    feature_name: str
    value: float


class AnomalyEvent(BaseModel):
    """Schema for detected anomaly events."""
    service: str
    detected_at: datetime
    server_id: str
    metric: str
    severity: Severity
    score: float
    predicted: float
    actual: float
    description: str


class ForecastRequest(BaseModel):
    """API request for forecast endpoint."""
    server_id: str
    metric: str = "cpu"
    horizon: int = Field(default=12, ge=1, le=96)


class ForecastResponse(BaseModel):
    """API response for forecast endpoint."""
    server_id: str
    metric: str
    timestamps: list[str]
    predicted: list[float]
    lower_bound: list[float]
    upper_bound: list[float]


class SearchRequest(BaseModel):
    """API request for search endpoint."""
    query: str
    mode: str = Field(default="hybrid", pattern="^(hybrid|semantic|keyword)$")
    top_k: int = Field(default=20, ge=1, le=100)
    filters: Optional[dict] = None


class SearchResult(BaseModel):
    """Single search result."""
    log_id: str
    timestamp: str
    server_id: str
    service: str
    level: str
    message: str
    score: float
    source: str  # "semantic", "keyword", or "hybrid"


class SearchResponse(BaseModel):
    """API response for search endpoint."""
    query: str
    mode: str
    total: int
    results: list[SearchResult]
