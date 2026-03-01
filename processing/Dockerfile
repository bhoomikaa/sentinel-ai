FROM bitnami/spark:3.5.0

USER root

WORKDIR /app

COPY processing/ ./processing/

CMD ["spark-submit", "--master", "local[*]", "processing/spark_batch.py"]
