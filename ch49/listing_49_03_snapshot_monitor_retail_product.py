"""
Chapter 49, Listing 49.3 - Snapshot monitor on the retail product catalog. The catalog gets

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


# Snapshot monitor on the retail product catalog. The catalog gets
# rewritten every night by the merchandising team's pipeline; this
# monitor runs right after and compares new vs previous.

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.catalog import (
    MonitorSnapshot,
    MonitorCronSchedule,
)

w = WorkspaceClient()

w.quality_monitors.create(
    table_name="main_prod.retail.product_catalog",
    output_schema_name="main_prod.retail_ops",
    snapshot=MonitorSnapshot(),          # no granularity or timestamp needed
    slicing_exprs=[
        "category",
        "CASE WHEN is_active THEN 'active' ELSE 'inactive' END",
    ],
    # Optional: compare against a hand-curated baseline the merchandising
    # team considers the "known good" state of the catalog.
    baseline_table_name="main_prod.retail_ops.product_catalog_baseline",
    schedule=MonitorCronSchedule(
        quartz_cron_expression="0 0 3 * * ?",
        timezone_id="Asia/Kolkata",
    ),
)
