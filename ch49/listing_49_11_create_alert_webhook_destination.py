"""
Chapter 49, Listing 49.11 - Create the alert with a webhook destination. The webhook payload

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


# Create the alert with a webhook destination. The webhook payload
# triggers a Lakeflow job that runs the retrain_on_drift.py notebook
# from Chapter 48 Section 48.6.
#
# Real SDK shape (databricks-sdk 0.110.0):
#   * AlertCondition uses `op=`, not `operator=`.
#   * AlertConditionOperand.column takes an `AlertOperandColumn(name=...)`,
#     not an `AlertOperandValue`.
#   * AlertCondition.threshold takes an `AlertConditionThreshold(value=
#     AlertOperandValue(double_value=...))`, not a bare `AlertOperandValue`.
#   * `AlertEvaluation` is not a real SDK symbol.
#   * Notification destinations use the `settings.Config` dataclass with
#     typed fields like `generic_webhook=GenericWebhookConfig(url=...)`,
#     not a free-form dict.
#   * Linking destinations to an alert is done via the alert's
#     `notify_on_ok` / `seconds_to_retrigger` fields and `update_mask`,
#     not via a separate `notification_destinations=[...]` kwarg on
#     `w.alerts.update`.

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import (
    CreateAlertRequestAlert,
    UpdateAlertRequestAlert,
    AlertCondition,
    AlertConditionOperand,
    AlertConditionThreshold,
    AlertOperandColumn,
    AlertOperandValue,
    AlertOperator,
)
from databricks.sdk.service.settings import Config, GenericWebhookConfig

w = WorkspaceClient()

# 1) Create the alert against the drift-violations query.
alert = w.alerts.create(alert=CreateAlertRequestAlert(
    display_name        = "Retail: user_features drift alert",
    query_id            = "<query_id_of_the_SELECT_above>",
    condition           = AlertCondition(
        op       = AlertOperator.GREATER_THAN,
        operand  = AlertConditionOperand(
            column = AlertOperandColumn(name="violations"),
        ),
        threshold = AlertConditionThreshold(
            value = AlertOperandValue(double_value=0.0),
        ),
    ),
    seconds_to_retrigger = 3600,   # do not page twice within the same hour
))

# 2) Create the webhook destination via the typed Config dataclass.
dest = w.notification_destinations.create(
    display_name = "retail-drift-webhook",
    config       = Config(
        generic_webhook = GenericWebhookConfig(
            url = "https://<workspace>.azuredatabricks.net/api/2.1/jobs/run-now",
            # The Databricks SDK encrypts the password (token); set
            # `password=<token>` and the workspace stores it.
            password = "<dapi_token_from_secret>",
        ),
    ),
)

# 3) Wiring the destination to the alert is not done through `w.alerts.update`.
# Use the workspace UI (Alert → Add destination → pick the webhook) OR call
# the workspace REST endpoint `/api/2.0/sql/alerts/<id>/subscriptions` directly.
# The SDK does not expose a typed subscription-attach call as of 0.110.0.
