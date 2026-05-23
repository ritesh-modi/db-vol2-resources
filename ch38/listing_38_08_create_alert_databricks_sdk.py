"""
Chapter 38, Listing 38.8 - Create an alert via the Databricks SDK. The alert wraps the scheduled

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


# Create an alert via the Databricks SDK. The alert wraps the scheduled
# query above and fires when any row is returned.

from databricks.sdk import WorkspaceClient
from databricks.sdk.service import sql

w = WorkspaceClient()

alert = w.alerts.create(
    query_id    = "01f2b3c4-5d6e-7f89-a012-3b4c5d6e7f89",  # the scheduled query
    name        = "retail-churn-breach",
    trigger = sql.AlertCondition(
        op       = sql.AlertOperator.GREATER_THAN,
        operand  = {"column": {"name": "churn_rate"}},
        threshold= {"value": {"double_value": 0.035}},
    ),
    notifications = [
        {"destination_id": "pagerduty-retail-oncall"},
        {"destination_id": "slack-retail-alerts"},
        {"destination_id": "email-retail-team"},
    ],
    options = {
        "empty_result_state": "ok",   # no rows = no alert
        "muted":              False,
        "schedule":           "0 55 7 * * ?",
    },
)
print(f"Alert created: {alert.id}")
