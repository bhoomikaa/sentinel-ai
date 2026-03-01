# Sentinel AI — Convenience commands

.PHONY: up down download preprocess ingest train index serve demo all health

# Start all services
up:
	docker compose up -d
	@echo "Waiting for services to be healthy..."
	@sleep 15
	@echo "Run 'make health' to check status"

# Stop all services
down:
	docker compose down

# Download real datasets (PSM, SMD, NAB)
download:
	@echo "Downloading PSM, SMD, NAB datasets..."
	cd data && python downloader.py

# Preprocess data + generate synthetic logs
preprocess:
	@echo "Preprocessing data and augmenting logs..."
	cd data && python preprocessor.py && python log_augmenter.py

# Ingest data to Kafka (run producer + consumer)
ingest:
	@echo "Producing to Kafka (ensure Kafka is up: make up)..."
	PYTHONPATH=. python -m ingestion.kafka_producer --source combined --speed 100
	@echo "Run kafka_consumer in another terminal: PYTHONPATH=. python -m ingestion.kafka_consumer"

# Train model (Optuna + ONNX + register)
train:
	@echo "Training forecaster model..."
	PYTHONPATH=. python -m models.forecaster.train
	@echo "Running Optuna optimization..."
	PYTHONPATH=. python -m models.optimization.optuna_tuner
	@echo "Exporting to ONNX..."
	PYTHONPATH=. python -m models.optimization.onnx_export

# Build FAISS index + index Elasticsearch
index:
	@echo "Building FAISS index and indexing Elasticsearch..."
	PYTHONPATH=. python -m models.embeddings.index_builder
	@echo "Indexing logs in Elasticsearch (run scripts/index_elasticsearch.py if exists)"

# Serve (TorchServe + API — API runs via docker compose)
serve:
	@echo "API and Dashboard run via docker compose. Use 'make up'"

# Open dashboard in browser
demo:
	@echo "Open http://localhost:3000 in your browser"
	@open http://localhost:3000 2>/dev/null || xdg-open http://localhost:3000 2>/dev/null || echo "Open http://localhost:3000 manually"

# Full pipeline: up -> download -> preprocess -> train -> demo
all: up
	@echo "=== Phase 1: Data ==="
	$(MAKE) download
	$(MAKE) preprocess
	@echo "=== Phase 2: Ingest (run consumer separately) ==="
	$(MAKE) ingest
	@echo "=== Phase 3: Train ==="
	$(MAKE) train
	@echo "=== Phase 4: Index ==="
	$(MAKE) index
	@echo "=== Done! Open dashboard ==="
	$(MAKE) demo

# Health check
health:
	@curl -s http://localhost:8000/api/health | python -m json.tool 2>/dev/null || echo "API not running. Run 'make up' first"
