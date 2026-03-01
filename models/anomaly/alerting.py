"""
Alert generation for detected anomalies.
Structures alerts and writes to Cassandra anomalies table.
"""

from datetime import datetime
from models.anomaly.severity import compute_severity, detect_cascading


def generate_alert(
    server_id: str,
    service: str,
    metric: str,
    actual: float,
    predicted: float,
    score: float,
    duration_minutes: int = 1,
    affected_metrics: int = 1,
    is_cascading: bool = False,
) -> dict:
    """Generate a structured anomaly alert."""
    severity_info = compute_severity(
        score=score,
        duration_minutes=duration_minutes,
        affected_metrics=affected_metrics,
        is_cascading=is_cascading,
    )

    deviation = actual - predicted
    direction = "above" if deviation > 0 else "below"

    description = (
        f"{metric} on {server_id} is {abs(deviation):.2f} {direction} forecast "
        f"(actual={actual:.2f}, predicted={predicted:.2f}). "
        f"Anomaly score: {score:.2f}, duration: {duration_minutes}min."
    )

    if is_cascading:
        description += " CASCADING: affecting downstream services."

    return {
        "service": service,
        "detected_at": datetime.utcnow().isoformat(),
        "server_id": server_id,
        "metric": metric,
        "severity": severity_info["severity"],
        "score": severity_info["adjusted_score"],
        "predicted": predicted,
        "actual": actual,
        "description": description,
    }


def generate_root_cause_hypothesis(anomaly: dict, related_anomalies: list[dict]) -> dict:
    """
    Generate a root-cause hypothesis for an anomaly.

    Analyzes temporal ordering of related anomalies to infer causation.
    """
    hypothesis = {
        "anomaly_id": f"{anomaly['service']}_{anomaly['detected_at']}",
        "primary_metric": anomaly["metric"],
        "primary_service": anomaly["service"],
        "probable_cause": "unknown",
        "confidence": 0.0,
        "evidence": [],
        "recommendation": "",
    }

    if not related_anomalies:
        hypothesis["probable_cause"] = f"{anomaly['metric']} deviation on {anomaly['server_id']}"
        hypothesis["confidence"] = 0.5
        hypothesis["recommendation"] = f"Investigate {anomaly['metric']} on {anomaly['server_id']}"
        return hypothesis

    # Find earliest anomaly (potential root cause)
    earliest = min(related_anomalies, key=lambda a: a.get("detected_at", ""))

    if earliest.get("detected_at", "") < anomaly.get("detected_at", ""):
        hypothesis["probable_cause"] = (
            f"Upstream {earliest['metric']} anomaly on {earliest.get('service', 'unknown')} "
            f"(detected {earliest['detected_at']})"
        )
        hypothesis["confidence"] = 0.7
        hypothesis["evidence"].append(
            f"{earliest['service']}.{earliest['metric']} spiked before {anomaly['service']}.{anomaly['metric']}"
        )
        hypothesis["recommendation"] = (
            f"Check {earliest['service']} on {earliest.get('server_id', 'unknown')} first — "
            f"likely the upstream cause."
        )
    else:
        hypothesis["probable_cause"] = f"Direct {anomaly['metric']} issue on {anomaly['server_id']}"
        hypothesis["confidence"] = 0.6
        hypothesis["recommendation"] = f"Investigate {anomaly['metric']} directly on {anomaly['server_id']}"

    return hypothesis
