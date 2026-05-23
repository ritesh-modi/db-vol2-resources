"""
Chapter 47, Listing 47.18 - The velocity-stack pattern. A single streaming job writes five

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER A: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk
"""

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# The velocity-stack pattern. A single streaming job writes five
# windowed counts to the feature table at once.
from pyspark.sql import functions as F

events = (spark.readStream
    .format("delta")
    .table("main_prod.payments.bronze_auths"))

windows = {"5min": "5 minutes", "1h": "1 hour", "24h": "24 hours"}

for name, w in windows.items():
    (events
        .groupBy(F.window("auth_ts", w), "card_id")
        .agg(F.count("*").alias(f"txn_count_{name}"))
        .selectExpr("card_id",
                    "window.end AS feature_ts",
                    f"txn_count_{name}")
        .writeStream.format("delta")
        .option("checkpointLocation", f"/chk/fraud_velocity/{name}")
        .toTable(f"main_prod.payments.card_velocity_{name}"))

# The velocity feature table joins these three windowed tables on
# (card_id, feature_ts) so the fraud model reads all three in one lookup.
