"""
Anomaly detection from forecast residuals.

Strategies:
- Residual-based: anomaly if |actual - predicted| > k * rolling_std
- Z-score based: anomaly if z-score exceeds dynamic threshold
- Isolation Forest ensemble option
"""

import numpy as np
from dataclasses import dataclass


@dataclass
class DetectionConfig:
    residual_threshold_k: float = 3.0      # k standard deviations
    rolling_window: int = 30               # Rolling window for adaptive threshold
    min_duration: int = 3                  # Minimum consecutive points for anomaly
    zscore_threshold: float = 3.0
    use_isolation_forest: bool = False


class AnomalyDetector:
    """Detect anomalies from forecasting residuals."""

    def __init__(self, config: DetectionConfig | None = None):
        self.config = config or DetectionConfig()

    def detect_residual_based(
        self,
        actual: np.ndarray,
        predicted: np.ndarray,
    ) -> dict:
        """
        Detect anomalies based on forecast residuals with dynamic thresholding.

        Returns dict with keys: anomaly_mask, scores, thresholds
        """
        residuals = np.abs(actual - predicted)

        # Compute rolling statistics for adaptive threshold
        n = len(residuals)
        w = self.config.rolling_window
        rolling_mean = np.zeros(n)
        rolling_std = np.zeros(n)

        for i in range(n):
            start = max(0, i - w)
            window = residuals[start:i+1]
            rolling_mean[i] = np.mean(window)
            rolling_std[i] = np.std(window) if len(window) > 1 else residuals[i]

        # Dynamic threshold: mean + k * std
        thresholds = rolling_mean + self.config.residual_threshold_k * np.maximum(rolling_std, 1e-8)

        # Detect
        raw_anomalies = residuals > thresholds

        # Filter by minimum duration
        anomaly_mask = self._filter_by_duration(raw_anomalies, self.config.min_duration)

        # Anomaly scores (normalized residuals)
        scores = residuals / np.maximum(thresholds, 1e-8)

        return {
            "anomaly_mask": anomaly_mask,
            "scores": scores,
            "thresholds": thresholds,
            "residuals": residuals,
        }

    def detect_zscore_based(
        self,
        values: np.ndarray,
    ) -> dict:
        """Detect anomalies using rolling Z-scores."""
        n = len(values)
        w = self.config.rolling_window
        z_scores = np.zeros(n)

        for i in range(n):
            start = max(0, i - w)
            window = values[start:i+1]
            mean = np.mean(window)
            std = np.std(window)
            z_scores[i] = (values[i] - mean) / max(std, 1e-8)

        raw_anomalies = np.abs(z_scores) > self.config.zscore_threshold
        anomaly_mask = self._filter_by_duration(raw_anomalies, self.config.min_duration)

        return {
            "anomaly_mask": anomaly_mask,
            "z_scores": z_scores,
        }

    def detect_combined(
        self,
        actual: np.ndarray,
        predicted: np.ndarray,
    ) -> dict:
        """
        Combined detection using multiple strategies.
        An anomaly is flagged if ANY strategy detects it.
        """
        residual_result = self.detect_residual_based(actual, predicted)
        zscore_result = self.detect_zscore_based(actual)

        # Union of detections
        combined_mask = residual_result["anomaly_mask"] | zscore_result["anomaly_mask"]

        # Combined score (max of normalized scores)
        combined_scores = np.maximum(
            residual_result["scores"],
            np.abs(zscore_result["z_scores"]) / self.config.zscore_threshold,
        )

        return {
            "anomaly_mask": combined_mask,
            "scores": combined_scores,
            "residual_result": residual_result,
            "zscore_result": zscore_result,
        }

    @staticmethod
    def _filter_by_duration(mask: np.ndarray, min_duration: int) -> np.ndarray:
        """Filter anomalies to keep only those lasting >= min_duration consecutive points."""
        if min_duration <= 1:
            return mask

        filtered = np.zeros_like(mask)
        count = 0

        for i in range(len(mask)):
            if mask[i]:
                count += 1
            else:
                if count >= min_duration:
                    filtered[i - count:i] = True
                count = 0

        # Handle trailing anomaly
        if count >= min_duration:
            filtered[len(mask) - count:] = True

        return filtered
