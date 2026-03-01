FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir confluent-kafka pandas pyarrow

COPY ingestion/ ./ingestion/
COPY storage/ ./storage/
COPY data/processed/ ./data/processed/
COPY data/sample/ ./data/sample/

CMD ["python", "ingestion/kafka_producer.py", "--source", "combined", "--speed", "100"]
