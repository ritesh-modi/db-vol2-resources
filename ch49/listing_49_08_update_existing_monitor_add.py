"""
Chapter 49, Listing 49.8 - Update an existing monitor to add explicit thresholds on specific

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

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Update an existing monitor.
#
# Real SDK shape (databricks-sdk 0.110.0): there is NO `thresholds=` kwarg
# on `w.quality_monitors.update(...)`, and `MonitorThresholds` /
# `MonitorMetricThreshold` are not real SDK classes. Lakehouse Monitoring
# does not expose programmable per-built-in-metric thresholds via the SDK
# — built-in metrics (PSI, null rate, etc.) are reported into the
# `<table>_drift_metrics` table, and thresholds are enforced by a SQL
# alert query on top of that table (see Listing 49.10 and 49.11).
#
# The kwarg the chapter showed as `notifications_config=` is also
# fictional; the real kwarg is `notifications=MonitorNotifications(...)`,
# which only carries `on_failure` and `on_new_classification_tag_detected`
# destinations. Each destination is a `MonitorDestination(email_addresses=[...])`.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.catalog import (
    MonitorTimeSeries,
    MonitorNotifications,
    MonitorDestination,
)

w = WorkspaceClient()

w.quality_monitors.update(
    table_name="main_prod.retail.user_features",
    output_schema_name="main_prod.retail_ops",
    time_series=MonitorTimeSeries(
        granularities=["1 day", "1 week"],
        timestamp_col="feature_ts",
    ),
    notifications=MonitorNotifications(
        on_failure=MonitorDestination(
            email_addresses=["retail-mlops@contoso.com"],
        ),
    ),
    # custom_metrics=[...],   # keep existing — pass the same list that was
                              # registered at create_or_last update; the API
                              # replaces the whole list per call.
)

# To enforce explicit thresholds, write an alert query on the drift table
# (Listing 49.10) and create an alert (Listing 49.11). Example:
#
#   SELECT count(*) AS violations
#   FROM main_prod.retail_ops.user_features_drift_metrics
#   WHERE window.start >= current_date - INTERVAL 1 DAY
#     AND (
#         (column_name = 'spend_30d' AND js_distance > 0.25)
#      OR (column_name = 'spend_30d' AND percent_null > 0.02)
#      OR (column_name = 'orders_30d' AND js_distance > 0.20)
#     )
