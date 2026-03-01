FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir \
    fastapi==0.109.0 \
    uvicorn[standard]==0.27.0 \
    numpy \
    pydantic==2.5.3 \
    cassandra-driver

COPY serving/ ./serving/
COPY storage/ ./storage/
COPY data/ ./data/

EXPOSE 8000

CMD ["uvicorn", "serving.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
