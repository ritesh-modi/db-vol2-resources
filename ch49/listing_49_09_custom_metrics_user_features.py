"""
Chapter 49, Listing 49.9 - Custom metrics on the user_features monitor. These run as part of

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


# Custom metrics on the user_features monitor. These run as part of
# the monitor on every schedule; their results land in the metric table
# next to the built-ins.

from databricks.sdk.service.catalog import (
    MonitorMetric,
    MonitorMetricType,
)

custom_metrics = [
    # 1) An aggregate: average spend per user per day.
    MonitorMetric(
        type=MonitorMetricType.CUSTOM_METRIC_TYPE_AGGREGATE,
        name="avg_spend_30d",
        input_columns=[":table"],                 # compute over the whole table
        definition="avg(spend_30d)",
        output_data_type="DOUBLE",
    ),

    # 2) A derived per-row expression, then aggregated.
    #    Fraction of users whose orders_30d jumped by more than 3x their usual.
    MonitorMetric(
        type=MonitorMetricType.CUSTOM_METRIC_TYPE_AGGREGATE,
        name="fraction_users_tripled_orders",
        input_columns=[":table"],
        definition=(
            "avg(CASE WHEN orders_30d > 3 * avg_orders_30d_baseline "
            "         THEN 1.0 ELSE 0.0 END)"
        ),
        output_data_type="DOUBLE",
    ),

    # 3) A drift metric: Wasserstein distance on a numeric column.
    MonitorMetric(
        type=MonitorMetricType.CUSTOM_METRIC_TYPE_DRIFT,
        name="wasserstein_spend_30d",
        input_columns=["spend_30d"],
        definition=(
            "SELECT approx_wasserstein(current_col, baseline_col) "
            "FROM current, baseline"
        ),
        output_data_type="DOUBLE",
    ),
]

# Attach them on monitor create or update:
w.quality_monitors.update(
    table_name="main_prod.retail.user_features",
    output_schema_name="main_prod.retail_ops",
    time_series=MonitorTimeSeries(
        granularities=["1 day", "1 week"],
        timestamp_col="feature_ts",
    ),
    custom_metrics=custom_metrics,
)
