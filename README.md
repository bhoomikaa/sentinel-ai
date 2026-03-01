# SENTINEL AI

**Real-Time Infrastructure Anomaly Detection & Root-Cause Search Platform**

A portfolio project demonstrating production ML systems: Kafka streaming, Spark feature engineering, Cassandra storage, PyTorch forecasting, FAISS/Elasticsearch hybrid search, and anomaly detection with root-cause analysis.

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        SENTINEL AI ARCHITECTURE                             │
│                                                                             │
│  ┌──────────┐    ┌─────────┐    ┌──────────────┐    ┌───────────┐          │
│  │ Synthetic│───▶│  Kafka  │───▶│ Spark Stream │───▶│ Cassandra │          │
│  │ Data Gen │    │ Broker  │    │ + Batch Jobs │    │   (Store)  │          │
│  └──────────┘    └─────────┘    └──────┬───────┘    └─────┬─────┘          │
│                                        │                  │                 │
│                                        ▼                  ▼                 │
│                                 ┌─────────────┐   ┌────────────┐            │
│                                 │  PyTorch    │   │  Feature   │            │
│                                 │  Forecaster │   │  Store     │            │
│                                 │  (LSTM/TF)  │   │ (Cassandra)│            │
│                                 └──────┬──────┘   └────────────┘            │
│                                        │                                    │
│                                        ▼                                    │
│                                 ┌─────────────┐                             │
│                                 │   Anomaly   │                             │
│                                 │   Detector  │                             │
│                                 └──────┬──────┘                             │
│                                        │                                    │
│                          ┌─────────────┼──────────────┐                     │
│                          ▼             ▼              ▼                     │
│                   ┌───────────┐ ┌────────────┐ ┌───────────┐               │
│                   │   FAISS   │ │Elasticsearch│ │ TorchServe│               │
│                   │ (Vector)  │ │ (Keyword)  │ │  (Serve)  │               │
│                   └─────┬─────┘ └─────┬──────┘ └─────┬─────┘               │
│                         │             │              │                     │
│                         └──────┬──────┘              │                     │
│                                ▼                     │                     │
│                         ┌────────────┐                │                     │
│                         │   Hybrid   │◀───────────────┘                     │
│                         │   Search   │                                      │
│                         │   Ranker   │                                      │
│                         └─────┬──────┘                                      │
│                               │                                              │
│                               ▼                                              │
│                    ┌─────────────────────┐                                   │
│                    │   FastAPI Gateway   │                                   │
│                    └──────────┬──────────┘                                   │
│                               │                                              │
│         ┌──────────┐         │          ┌──────────┐                         │
│         │  MLflow  │◀────────┤          │  React   │                         │
│         │ Registry │         └─────────▶│Dashboard │                         │
│         └──────────┘                    └──────────┘                         │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| Streaming | Kafka, Spark Structured Streaming |
| Storage | Cassandra (time-series) |
| Search | FAISS (vector), Elasticsearch (keyword), RRF hybrid |
| ML | PyTorch (LSTM/Transformer), Optuna, ONNX |
| Serving | TorchServe, FastAPI, MLflow |
| UI | React, Vite, Tailwind, Recharts, Framer Motion |

---

## Datasets (Real-World)

| Dataset | Source | Description |
|---------|--------|-------------|
| **PSM** | [eBay RANSynCoders](https://github.com/eBay/RANSynCoders) | 25-dim production server metrics with labeled anomalies |
| **SMD** | [OmniAnomaly](https://github.com/NetManAIOps/OmniAnomaly) | 5 weeks, 28 machines, multivariate |
| **NAB** | [Numenta NAB](https://github.com/numenta/NAB) | AWS CloudWatch + known-cause anomalies |

**Log messages** are synthetically augmented from real anomaly labels — contextual ERROR/WARN logs generated at anomaly timestamps. See `data/log_augmenter.py` and `data/README.md` for details.

---

## Quick Start

```bash
# 1. Clone and configure
cp .env.example .env

# 2. Start all services
make up

# 3. Download datasets
make download

# 4. Preprocess + augment logs
make preprocess

# 5. Ingest to Kafka (run consumer in another terminal)
make ingest

# 6. Train model
make train

# 7. Open dashboard
make demo
```

Dashboard: **http://localhost:3000**  
API docs: **http://localhost:8000/docs**

---

## Project Structure

```
sentinel-ai/
├── data/              # Download, preprocess, log augmentation
├── ingestion/         # Kafka producer/consumer
├── processing/        # Spark batch + streaming
├── storage/           # Cassandra client, feature store
├── models/            # Forecaster, anomaly detector, embeddings, optimization
├── search/            # FAISS, Elasticsearch, hybrid ranker
├── serving/           # FastAPI, TorchServe, MLflow
├── dashboard/         # React UI
├── scripts/           # setup.sh, seed_data.sh, train_and_deploy.sh
└── tests/             # Unit tests
```

---

## Makefile Targets

| Target | Description |
|--------|-------------|
| `make up` | Start Docker Compose (all services) |
| `make down` | Stop services |
| `make download` | Download PSM, SMD, NAB datasets |
| `make preprocess` | Preprocess + log augmentation |
| `make ingest` | Produce to Kafka |
| `make train` | Train forecaster + Optuna + ONNX |
| `make index` | Build FAISS index |
| `make demo` | Open dashboard |
| `make all` | Full pipeline |
| `make health` | Check API health |

---

## Docker Services

| Service | Port |
|---------|------|
| Kafka | 9092 |
| Cassandra | 9042 |
| Elasticsearch | 9200 |
| Spark Master UI | 8080 |
| MLflow | 5000 |
| TorchServe | 8081 (inference) |
| API | 8000 |
| Dashboard | 3000 |

---

## License

MIT
