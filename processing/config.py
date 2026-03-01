"""Spark session configuration for Sentinel AI."""

import os

SPARK_MASTER = os.getenv("SPARK_MASTER", "local[*]")
SPARK_APP_NAME = "sentinel-ai"

CASSANDRA_HOST = os.getenv("CASSANDRA_HOST", "localhost")
CASSANDRA_PORT = os.getenv("CASSANDRA_PORT", "9042")

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")

SPARK_CONFIG = {
    "spark.app.name": SPARK_APP_NAME,
    "spark.master": SPARK_MASTER,
    "spark.cassandra.connection.host": CASSANDRA_HOST,
    "spark.cassandra.connection.port": CASSANDRA_PORT,
    "spark.sql.shuffle.partitions": "4",
    "spark.sql.streaming.checkpointLocation": "/tmp/sentinel-checkpoints",
    "spark.jars.packages": ",".join([
        "com.datastax.spark:spark-cassandra-connector_2.12:3.4.1",
        "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0",
    ]),
}
