"""
Chapter 54, Listing 54.1 - Bronze ingestion via Auto Loader + Lakeflow Connect.

TIER C (deploy-only): this file is the SOURCE of a Spark Declarative
Pipelines (SDP) pipeline. It cannot be executed as a plain Python
script. The @dlt.table decorators register definitions with the SDP
runtime; only SDP calls them. To make this file "run":

    HOW TO RUN
    ----------
    Prerequisites:
        export DATABRICKS_HOST=...
        export DATABRICKS_TOKEN=...
        pip install databricks-sdk databricks-cli

    Option 1: deploy via the Databricks CLI (one-off).
        databricks pipelines create --json '{
            "name": "retail_bronze",
            "catalog": "retail",
            "target": "bronze",
            "libraries": [{"notebook": {"path": "<path to this file>"}}],
            "continuous": false
        }'
        databricks pipelines start-update --pipeline-id <returned-id>

    Option 2: deploy as part of the Chapter 54 bundle (listing 54.12).
        databricks bundle deploy --target dev
        databricks bundle run retail_bronze_pipeline --target dev

Paths (abfss://...) assume the ADLS Gen2 containers described in Chapter 54.
Replace `retailake.dfs.core.windows.net` with your storage account.

The second table (bronze_orders) reads from a Lakeflow Connect managed
connector (`lakeflow_connect.retail_ops.orders_cdc`) that must be created
in the workspace UI before this pipeline runs.
"""

from pyspark.sql import functions as F

from _runtime import dlt, spark  # injected by Databricks in production


# Auto Loader ingesting click-event JSON files from ADLS into a bronze
# Delta table. Runs as an SDP streaming source.
@dlt.table(
    name="bronze_click_events",
    comment="Raw click events from the storefront; schema inferred.",
    table_properties={"quality": "bronze"},
)
def bronze_click_events():
    return (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option(
            "cloudFiles.schemaLocation",
            "abfss://checkpoints@retailake.dfs.core.windows.net/bronze_clicks",
        )
        .option("cloudFiles.inferColumnTypes", "true")
        .load("abfss://events@retailake.dfs.core.windows.net/clicks/")
    )


# Lakeflow Connect capturing the orders table from the operational Postgres.
# Declared as a managed connector; the platform handles change-data-feed
# replication and bronze landing.
@dlt.table(
    name="bronze_orders",
    comment="Orders CDC from operational Postgres; captured by Lakeflow Connect.",
)
def bronze_orders():
    return dlt.read_stream("lakeflow_connect.retail_ops.orders_cdc")
