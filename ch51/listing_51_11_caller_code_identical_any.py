"""
Chapter 51, Listing 51.11 - Caller code is identical to any Model Serving call.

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


# Caller code is identical to any Model Serving call.
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

resp = w.serving_endpoints.query(
    name="retail-sentiment",
    dataframe_records=[
        {"text": "Arrived broken; want a refund."},
        {"text": "Great product, fast delivery!"},
    ],
)
print(resp.predictions)
# [{'label': 'escalation', 'confidence': 0.94},
#  {'label': 'positive',   'confidence': 0.97}]
