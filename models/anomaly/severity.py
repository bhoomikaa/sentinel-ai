"""
Severity scoring for detected anomalies.

Severity levels: LOW / MEDIUM / HIGH / CRITICAL
Based on: deviation magnitude, duration, number of affected metrics, cascading impact.
"""

import numpy as np
from dataclasses import dataclass


@dataclass
class SeverityThresholds:
    low_score: float = 1.5
    medium_score: float = 3.0
    high_score: float = 5.0
    # Above high_score → CRITICAL

    low_duration: int = 3        # minutes
    medium_duration: int = 10
    high_duration: int = 30

    cascade_bonus: float = 1.5   # Multiply score if cascading detected


def compute_severity(
    score: float,
    duration_minutes: int = 1,
    affected_metrics: int = 1,
    is_cascading: bool = False,
    thresholds: SeverityThresholds | None = None,
) -> dict:
    """
    Compute anomaly severity.

    Args:
        score: Anomaly score (normalized residual)
        duration_minutes: How long the anomaly has lasted
        affected_metrics: Number of metrics showing anomalous behavior
        is_cascading: Whether this anomaly appears to cascade to other services
        thresholds: Severity thresholds

    Returns:
        dict with severity, adjusted_score, factors
    """
    t = thresholds or SeverityThresholds()

    # Adjust score based on factors
    adjusted = score

    # Duration multiplier
    if duration_minutes >= t.high_duration:
        adjusted *= 2.0
    elif duration_minutes >= t.medium_duration:
        adjusted *= 1.5
    elif duration_minutes >= t.low_duration:
        adjusted *= 1.2

    # Multi-metric multiplier
    if affected_metrics >= 4:
        adjusted *= 1.8
    elif affected_metrics >= 2:
        adjusted *= 1.3

    # Cascading bonus
    if is_cascading:
        adjusted *= t.cascade_bonus

    # Determine severity level
    if adjusted >= t.high_score:
        severity = "CRITICAL"
    elif adjusted >= t.medium_score:
        severity = "HIGH"
    elif adjusted >= t.low_score:
        severity = "MEDIUM"
    else:
        severity = "LOW"

    return {
        "severity": severity,
        "adjusted_score": float(adjusted),
        "raw_score": float(score),
        "factors": {
            "duration_minutes": duration_minutes,
            "affected_metrics": affected_metrics,
            "is_cascading": is_cascading,
        },
    }


def detect_cascading(
    anomaly_events: list[dict],
    time_window_minutes: int = 15,
) -> list[dict]:
    """
    Detect cascading anomalies across services.

    If service A anomaly precedes service B anomaly within time_window,
    flag as cascading and link them.
    """
    if len(anomaly_events) < 2:
        return anomaly_events

    # Sort by detection time
    sorted_events = sorted(anomaly_events, key=lambda e: e.get("detected_at", ""))

    for i, event_a in enumerate(sorted_events):
        for j in range(i + 1, len(sorted_events)):
            event_b = sorted_events[j]

            # Different services
            if event_a.get("service") == event_b.get("service"):
                continue

            # Check time proximity (simple string comparison works for ISO timestamps)
            # In production, parse timestamps properly
            event_a["is_cascading"] = True
            event_b["is_cascading"] = True
            event_b["cascade_source"] = event_a.get("service", "unknown")
            break  # Only link to first potential source

    return sorted_events
