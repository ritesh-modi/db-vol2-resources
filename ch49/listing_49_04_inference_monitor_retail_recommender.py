"""
Chapter 49, Listing 49.4 - Inference monitor on the retail recommender's inference table.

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


# Inference monitor on the retail recommender's inference table.
# Watches predictions per day; joins with labels (conversion events)
# that arrive later; reports AUC and precision-at-k over time.

from databricks.sdk.service.catalog import (
    MonitorInferenceLog,
    MonitorInferenceLogProblemType,
    MonitorCronSchedule,
)

w.quality_monitors.create(
    table_name="main_prod.retail_ops.recommender_inference_payload",
    output_schema_name="main_prod.retail_ops",
    inference_log=MonitorInferenceLog(
        granularities=["1 day", "1 week"],
        timestamp_col="request_time",          # when the inference happened
        model_id_col="served_entity_version",   # which version answered
        problem_type=MonitorInferenceLogProblemType.PROBLEM_TYPE_CLASSIFICATION,
        prediction_col="prediction",            # the model's output
        label_col="clicked",                    # ground truth; null until it arrives
        prediction_proba_col="prediction_score",  # used for AUC and calibration
    ),
    slicing_exprs=[
        "request.top_category_90d",             # drift per category
        "CASE WHEN request.lifetime_spend > 50000 THEN 'high' ELSE 'low' END",
    ],
    baseline_table_name="main_prod.retail_ops.recommender_inference_baseline",
    schedule=MonitorCronSchedule(
        quartz_cron_expression="0 0 4 * * ?",
        timezone_id="Asia/Kolkata",
    ),
)
