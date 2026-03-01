# Sentinel AI — Data

## Datasets (Real-World)

### PSM — eBay Pooled Server Metrics
- **Source**: https://github.com/eBay/RANSynCoders
- **Content**: 25 dimensions of production server metrics with labeled anomalies
- **Files**: train.csv, test.csv, test_label.csv

### SMD — Server Machine Dataset
- **Source**: https://github.com/NetManAIOps/OmniAnomaly
- **Content**: 5 weeks of data from 28 server machines in a computing cluster
- **Format**: Multivariate time series with labeled anomalies

### NAB — Numenta Anomaly Benchmark
- **Source**: https://github.com/numenta/NAB
- **Content**: realAWSCloudwatch/, realKnownCause/ (CPU, network, disk, latency)
- **Use**: Documented real-world anomaly causes for root-cause analysis

## Synthetic Log Augmentation

The metric datasets above provide **metrics only** — no text logs. We generate **synthetic log messages** aligned to real anomaly timestamps:

- **Pre-anomaly** (5–10 min before): Increased WARN log frequency
- **During anomaly**: ERROR/CRITICAL logs with realistic templates referencing actual metric values
- **Post-anomaly**: INFO-level recovery logs
- **Normal periods**: Sparse INFO/DEBUG logs at realistic rates

Templates include: connection pool exhaustion, timeouts, memory/CPU thresholds, circuit breaker events, etc. This is clearly documented as augmentation — not presented as real log data.

See `log_augmenter.py` for implementation.

## Directory Layout

```
data/
├── raw/           # Downloaded datasets (gitignored)
│   ├── psm/
│   ├── smd/
│   └── nab/
├── processed/     # Preprocessed data (gitignored)
│   ├── metrics/   # Parquet files
│   └── logs/      # JSONL augmented logs
└── sample/        # Small sample for testing (committed)
```
