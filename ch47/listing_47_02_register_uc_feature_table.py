"""
Chapter 47, Listing 47.2 - Register as a UC feature table.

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


# Register as a UC feature table.
from databricks.feature_engineering import FeatureEngineeringClient

fe = FeatureEngineeringClient()

UC_NAME = "main_prod.retail.user_features"

fe.create_table(
    name=UC_NAME,
    primary_keys=["user_id", "feature_ts"],
    timeseries_column="feature_ts",
    df=user_features,
    description=(
        "Per-user behavioral features for retail ML models. "
        "One row per user per daily snapshot. Source: "
        "main_prod.retail.orders. Owner: retail-mlops team."
    ),
    tags={
        "owner":  "retail-mlops",
        "domain": "customer_behavior",
        "grain":  "user_x_daily_snapshot",
    },
)

# Subsequent runs overwrite the table's contents; the metadata is fixed.
fe.write_table(
    name=UC_NAME,
    df=user_features,
    mode="merge",                   # upsert by primary key + timestamp
)
