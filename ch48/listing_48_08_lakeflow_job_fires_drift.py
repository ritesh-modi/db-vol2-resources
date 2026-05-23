"""
Chapter 48, Listing 48.8 - A Lakeflow job that fires on drift-alert webhook. The job runs the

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


# A Lakeflow job that fires on drift-alert webhook. The job runs the
# training pipeline and registers the resulting model in @dev.
#
# Triggered by: Lakehouse Monitoring alert on drift > 15% on any
# input feature of user_features.

import mlflow
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

def retrain_on_drift(drift_event: dict) -> None:
    '''Runs when the monitoring alert fires. drift_event carries the
    column(s) that drifted and the severity; included in the run tag
    so the post-mortem has the full provenance.'''

    mlflow.set_experiment("/Shared/retail_experiments/recommender")
    with mlflow.start_run(run_name=f"drift_retrain_{drift_event['alert_id']}") as run:
        mlflow.set_tag("trigger_kind",   "drift")
        mlflow.set_tag("drift_column",   drift_event["column"])
        mlflow.set_tag("drift_severity", str(drift_event["severity"]))
        mlflow.set_tag("alert_id",       drift_event["alert_id"])

        # Import the pipeline; keep it versioned in the training repo.
        from retail_recommender.training import train_and_log
        train_and_log()   # writes a new UC model version; log_model inside

    # The dev-to-staging promotion gate is a separate step.
    promote_dev_to_staging()
    print(f"Drift-triggered retrain done: run {run.info.run_id}")

# This function is the Lakeflow Job's Python task entry-point. The job
# definition is in a Databricks Asset Bundle, webhook-triggered by the
# monitor (Chapter 49 covers the monitor -> webhook wiring).
