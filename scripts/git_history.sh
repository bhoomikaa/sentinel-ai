#!/bin/bash
# Create granular commit history for Sentinel AI - many logical commits
set -e
cd "$(dirname "$0")/.."

git init
git config user.name "bhoomikaa"
git config user.email "bhoomikaa@users.noreply.github.com"

# 1. Initial setup
git add .gitignore .env.example
git commit -m "chore: add .gitignore and env template"

# 2. Data schemas
git add data/__init__.py data/schemas.py
git commit -m "feat(data): add Pydantic schemas for metrics, logs, anomalies"
# 3-6. Data pipeline
git add data/downloader.py
git commit -m "feat(data): add dataset downloader for PSM, SMD, NAB"
git add data/preprocessor.py
git commit -m "feat(data): add unified preprocessor with train/val/test split"
git add data/log_augmenter.py
git commit -m "feat(data): add synthetic log augmentation from anomaly labels"
git add data/README.md
git commit -m "docs(data): add dataset documentation and log augmentation notes"
# 7-8. Storage
git add storage/__init__.py storage/cassandra_schema.cql
git commit -m "feat(storage): add Cassandra schema for metrics, logs, features"
git add storage/cassandra_client.py storage/feature_store.py
git commit -m "feat(storage): add Cassandra client and feature store"
# 9-11. Ingestion
git add ingestion/__init__.py ingestion/config.py
git commit -m "feat(ingestion): add Kafka config and topic setup"
git add ingestion/kafka_producer.py
git commit -m "feat(ingestion): add Kafka producer for metrics and logs"
git add ingestion/kafka_consumer.py
git commit -m "feat(ingestion): add Kafka consumer with Cassandra write"
# 12-15. Processing
git add processing/__init__.py processing/config.py
git commit -m "feat(processing): add Spark config"
git add processing/feature_engineering.py
git commit -m "feat(processing): add rolling stats and feature engineering"
git add processing/spark_batch.py
git commit -m "feat(processing): add Spark batch feature job"
git add processing/spark_streaming.py
git commit -m "feat(processing): add Spark streaming from Kafka"
# 16-22. Models - forecaster
git add models/__init__.py models/forecaster/config.py
git commit -m "feat(models): add forecaster config"
git add models/forecaster/dataset.py
git commit -m "feat(forecaster): add PyTorch Dataset for time-series"
git add models/forecaster/lstm_model.py
git commit -m "feat(forecaster): add LSTM model"
git add models/forecaster/transformer_model.py
git commit -m "feat(forecaster): add Transformer model"
git add models/forecaster/train.py
git commit -m "feat(forecaster): add training loop with MLflow"
git add models/forecaster/evaluate.py
git commit -m "feat(forecaster): add evaluation metrics"
# 23-26. Models - anomaly
git add models/anomaly/detector.py
git commit -m "feat(anomaly): add residual-based anomaly detector"
git add models/anomaly/severity.py
git commit -m "feat(anomaly): add severity scoring and cascading detection"
git add models/anomaly/alerting.py
git commit -m "feat(anomaly): add alerting and Cassandra write"
# 27-29. Models - embeddings
git add models/embeddings/__init__.py models/embeddings/log_embedder.py
git commit -m "feat(embeddings): add sentence-transformers log embedder"
git add models/embeddings/index_builder.py
git commit -m "feat(embeddings): add FAISS index builder"
# 30-33. Models - optimization
git add models/optimization/optuna_tuner.py
git commit -m "feat(optimization): add Optuna hyperparameter tuning"
git add models/optimization/onnx_export.py
git commit -m "feat(optimization): add ONNX export"
git add models/optimization/quantize.py
git commit -m "feat(optimization): add INT8 quantization"
# 34-37. Search
git add search/__init__.py search/config.py
git commit -m "feat(search): add search config"
git add search/faiss_search.py
git commit -m "feat(search): add FAISS vector search"
git add search/elastic_search.py
git commit -m "feat(search): add Elasticsearch keyword search"
git add search/hybrid_ranker.py
git commit -m "feat(search): add RRF hybrid ranker"
# 38-45. Serving
git add serving/mlflow/config.py
git commit -m "feat(serving): add MLflow config"
git add serving/torchserve/handler.py serving/torchserve/config.properties
git commit -m "feat(serving): add TorchServe handler"
git add serving/api/middleware.py
git commit -m "feat(api): add request logging middleware"
git add serving/api/routes/health.py
git commit -m "feat(api): add health check route"
git add serving/api/routes/metrics.py
git commit -m "feat(api): add metrics routes with Cassandra fallback"
git add serving/api/routes/anomalies.py
git commit -m "feat(api): add anomalies routes with Cassandra fallback"
git add serving/api/routes/forecast.py serving/api/routes/search.py
git commit -m "feat(api): add forecast and search routes"
git add serving/api/services.py serving/api/main.py serving/api/Dockerfile
git commit -m "feat(api): add FastAPI main app and data services"
# 46-58. Dashboard
git add dashboard/package.json dashboard/package-lock.json dashboard/index.html
git commit -m "feat(dashboard): add React project setup"
git add dashboard/vite.config.js dashboard/tailwind.config.js dashboard/postcss.config.js
git commit -m "feat(dashboard): add Vite and Tailwind config"
git add dashboard/src/styles/globals.css dashboard/src/index.jsx
git commit -m "feat(dashboard): add global styles and entry point"
git add dashboard/src/utils/api.js dashboard/src/utils/formatters.js
git commit -m "feat(dashboard): add API client and formatters"
git add dashboard/src/components/Layout/Layout.jsx dashboard/src/components/Layout/Sidebar.jsx dashboard/src/components/Layout/TopBar.jsx
git commit -m "feat(dashboard): add Layout components"
git add dashboard/src/components/common/GlowCard.jsx dashboard/src/components/common/Sparkline.jsx dashboard/src/components/common/StatusBadge.jsx
git commit -m "feat(dashboard): add common UI components"
git add dashboard/src/components/Dashboard/MetricCards.jsx dashboard/src/components/Dashboard/ForecastChart.jsx
git commit -m "feat(dashboard): add MetricCards and ForecastChart"
git add dashboard/src/components/Dashboard/AnomalyTimeline.jsx dashboard/src/components/Dashboard/SeverityHeatmap.jsx
git commit -m "feat(dashboard): add AnomalyTimeline and SeverityHeatmap"
git add dashboard/src/pages/Dashboard.jsx dashboard/src/App.jsx
git commit -m "feat(dashboard): add Dashboard page and app routing"
git add dashboard/src/pages/RootCause.jsx dashboard/src/pages/Search.jsx dashboard/src/pages/Models.jsx dashboard/src/pages/Architecture.jsx
git commit -m "feat(dashboard): add RootCause, Search, Models, Architecture pages"
git add dashboard/Dockerfile dashboard/public/
git commit -m "feat(dashboard): add Dockerfile and assets"
# 59-63. Infrastructure
git add docker-compose.yml
git commit -m "feat(docker): add full Docker Compose stack"
git add docker-compose.demo.yml
git commit -m "feat(docker): add minimal demo compose"
git add Makefile
git commit -m "feat: add Makefile for common commands"
git add requirements.txt
git commit -m "chore: add requirements.txt"
git add scripts/setup.sh scripts/seed_data.sh scripts/train_and_deploy.sh scripts/git_history.sh
git commit -m "feat(scripts): add setup, seed, train, and git history scripts"
# 64-66. Documentation
git add README.md
git commit -m "docs: add README with architecture and quick start"
git add RUN.md
git commit -m "docs: add run instructions"
echo "Done. Total commits: $(git rev-list --count HEAD)"
