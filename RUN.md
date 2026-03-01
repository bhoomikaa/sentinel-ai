# How to Run Sentinel AI

## Option 1: Quick Demo (API + Dashboard, no infrastructure)

Runs with **simulated data** — no Kafka, Cassandra, or Elasticsearch.

```bash
# Terminal 1 — API (use port 8002 if 8000 is taken)
cd /Users/spartan/Desktop/sentinel-ai
python3 -m pip install fastapi uvicorn numpy pydantic
PYTHONPATH=. python3 -m uvicorn serving.api.main:app --host 0.0.0.0 --port 8002

# Terminal 2 — Dashboard (edit vite.config.js proxy to match API port)
cd dashboard
npm install
npm run dev
```

Open **http://localhost:3000** — dashboard proxies /api to the API

---

## Option 2: Minimal Docker (API + Dashboard)

```bash
# Stop any containers using 8000/3000 first
docker compose down
docker compose -f docker-compose.demo.yml down

# Start
docker compose -f docker-compose.demo.yml up -d
```

Open **http://localhost:3000**

---

## Option 3: Full Stack (Docker)

Requires ~8GB+ RAM for Cassandra + Elasticsearch. If Cassandra exits with 137, increase Docker Desktop memory.

```bash
cp .env.example .env
docker compose up -d

# Wait ~2 min for Cassandra/ES to be healthy, then:
make download
make preprocess
make ingest   # In another terminal: PYTHONPATH=. python -m ingestion.kafka_consumer
make train
```

Open **http://localhost:3000**

---

## Port Conflicts

- **8000 in use:** Stop the process or use `--port 8001` for uvicorn
- **3000 in use:** Dashboard uses next free port (check terminal output)
