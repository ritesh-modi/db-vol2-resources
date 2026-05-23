"""
Chapter 49, Listing 49.1 - Create a TimeSeries monitor on the retail user-features table.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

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

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Create a TimeSeries monitor on the retail user-features table.
# One call. The control plane picks up from here: runs the monitor on
# the schedule, writes the output tables, provisions the dashboard.

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.catalog import (
    MonitorTimeSeries,
    MonitorInferenceLog,
    MonitorSnapshot,
    MonitorCronSchedule,
    MonitorMetric,
    MonitorMetricType,
)

w = WorkspaceClient()

MONITORED_TABLE = "main_prod.retail.user_features"
OUTPUT_SCHEMA   = "main_prod.retail_ops"

monitor = w.quality_monitors.create(
    table_name=MONITORED_TABLE,
    output_schema_name=OUTPUT_SCHEMA,
    time_series=MonitorTimeSeries(
        granularities=["1 day", "1 week"],
        timestamp_col="feature_ts",
    ),
    # Slice by category so drift on 'electronics' vs 'apparel' is
    # reported separately. The metric table will have a slice_value
    # column you filter on.
    slicing_exprs=[
        "top_category_90d",
        "CASE WHEN lifetime_spend > 50000 THEN 'high' ELSE 'low' END",
    ],
    # Baseline: the reference distribution we compare against. Pick a
    # stable period the business considers normal.
    baseline_table_name="main_prod.retail_ops.user_features_baseline",
    # Schedule: run every day at 02:30. Cron is workspace time.
    schedule=MonitorCronSchedule(
        quartz_cron_expression="0 30 2 * * ?",
        timezone_id="Asia/Kolkata",
    ),
)

print(f"Monitor created for {MONITORED_TABLE}.")
print(f"Profile table: {monitor.profile_metrics_table_name}")
print(f"Drift table:   {monitor.drift_metrics_table_name}")
print(f"Dashboard:     {monitor.dashboard_id}")
