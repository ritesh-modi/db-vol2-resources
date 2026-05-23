"""
Chapter 54, Listing 54.10 - Lakehouse Monitoring across three profile types.

TIER B: runs end-to-end in a Databricks workspace after one-time setup that
this file performs on your behalf (idempotent).

Prerequisites (set before running):
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-sdk pyspark

The chapter assumes the following objects exist:
    retail.silver.orders_clean
    retail.gold.user_behavior_features            (+ _baseline)
    retail.ml.recs_inference_log
    retail.monitoring                             (output schema)

The setup block below creates minimal versions if absent so the
three monitor calls that follow succeed on a fresh workspace.
Creating monitors is a metadata operation; it is inexpensive, but a
monitor keeps computing on a schedule until it is dropped. Clean up
with `w.quality_monitors.delete(table_name=...)` when done.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk

NOTE: this listing provisions or calls managed cloud resources
(endpoints, monitors, feature tables, vector indexes, or similar).
Expect cost for anything long-lived; clean up after use.
"""

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.catalog import (
    MonitorInferenceLog,
    MonitorInferenceLogProblemType,
    MonitorTimeSeries,
    MonitorSnapshot,
    MonitorNotifications,
    MonitorDestination,
)

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# --- setup: idempotent bootstrap of source tables and output schema ---
CATALOG = "retail"

for schema in ["silver", "gold", "ml", "monitoring"]:
    spark.sql(f"CREATE CATALOG IF NOT EXISTS {CATALOG}")
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{schema}")

# silver.orders_clean: a small Delta with a timestamp col the monitor watches.
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {CATALOG}.silver.orders_clean (
        order_id STRING,
        country STRING,
        channel STRING,
        order_ts TIMESTAMP,
        amount_inr DOUBLE
    ) USING DELTA
""")
if spark.table(f"{CATALOG}.silver.orders_clean").count() == 0:
    spark.sql(f"""
        INSERT INTO {CATALOG}.silver.orders_clean VALUES
          ('o1','IN','web',current_timestamp(),1200.0),
          ('o2','IN','app',current_timestamp(),800.0),
          ('o3','US','web',current_timestamp(),1500.0)
    """)

# gold.user_behavior_features + baseline snapshot.
for t in ["user_behavior_features", "user_behavior_features_baseline"]:
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {CATALOG}.gold.{t} (
            user_id STRING,
            orders_30d INT,
            spend_30d DOUBLE,
            days_since_last_order INT
        ) USING DELTA
    """)
    if spark.table(f"{CATALOG}.gold.{t}").count() == 0:
        spark.sql(f"""
            INSERT INTO {CATALOG}.gold.{t} VALUES
              ('u1', 3, 4500.0,  5),
              ('u2', 1,  900.0, 30),
              ('u3', 5, 9000.0,  1)
        """)

# ml.recs_inference_log: request/response log the inference monitor reads.
# MonitorInferenceLog requires `label_col` and `prediction_col` to share
# the same data type. We use INT for both (0/1 classification labels).
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {CATALOG}.ml.recs_inference_log (
        request_ts    TIMESTAMP,
        model_version STRING,
        prediction    INT,          -- 0/1 class prediction (same type as clicked)
        clicked       INT
    ) USING DELTA
""")
if spark.table(f"{CATALOG}.ml.recs_inference_log").count() == 0:
    spark.sql(f"""
        INSERT INTO {CATALOG}.ml.recs_inference_log VALUES
          (current_timestamp(),'v1', 1, 1),
          (current_timestamp(),'v1', 0, 0),
          (current_timestamp(),'v1', 1, 1)
    """)
# --------------------------------------------------------------------


w = WorkspaceClient()

# Real SDK shape (databricks-sdk 0.110.0):
#
#   * `w.quality_monitors.create(...)` REQUIRES the positional
#     `assets_dir=` (path to a workspace folder for dashboard assets).
#     Calls that omit it fail with `missing 1 required positional argument`.
#   * `notifications=` is a typed `MonitorNotifications(...)`, not a dict.
#     Each destination is a typed `MonitorDestination(email_addresses=[...])`.

ASSETS_ROOT = "/Workspace/Users/<me>/retail_monitoring"

# Time-series monitor on silver orders. Watches row counts, null rates,
# value distributions, and category skew across 1-hour and 1-day windows.
w.quality_monitors.create(
    table_name=f"{CATALOG}.silver.orders_clean",
    output_schema_name=f"{CATALOG}.monitoring",
    assets_dir=f"{ASSETS_ROOT}/orders_clean",
    time_series=MonitorTimeSeries(
        timestamp_col="order_ts",
        granularities=["1 hour", "1 day"],
    ),
    slicing_exprs=["country", "channel"],
    notifications=MonitorNotifications(
        on_failure=MonitorDestination(
            email_addresses=["oncall@contoso.com"],
        ),
    ),
)

# Snapshot monitor on gold features. Baseline is last week's snapshot;
# anything that drifts more than 0.2 (Jensen-Shannon) raises an alert.
w.quality_monitors.create(
    table_name=f"{CATALOG}.gold.user_behavior_features",
    output_schema_name=f"{CATALOG}.monitoring",
    assets_dir=f"{ASSETS_ROOT}/user_behavior",
    snapshot=MonitorSnapshot(),
    baseline_table_name=f"{CATALOG}.gold.user_behavior_features_baseline",
)

# Inference-log monitor on the model's request/response log.
# Tracks accuracy (when labels arrive) and prediction drift (every hour).
w.quality_monitors.create(
    table_name=f"{CATALOG}.ml.recs_inference_log",
    output_schema_name=f"{CATALOG}.monitoring",
    assets_dir=f"{ASSETS_ROOT}/recs_inference",
    inference_log=MonitorInferenceLog(
        timestamp_col="request_ts",
        prediction_col="prediction",
        label_col="clicked",
        model_id_col="model_version",
        problem_type=MonitorInferenceLogProblemType.PROBLEM_TYPE_CLASSIFICATION,
        granularities=["1 hour", "1 day"],
    ),
)

print("Three monitors created. Inspect them in the Databricks Quality Monitoring UI.")
