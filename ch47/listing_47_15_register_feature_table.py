"""
Chapter 47, Listing 47.15 - jobs/register_feature_table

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


# jobs/register_feature_table.py
# Runs once at setup. Idempotent on repeated runs.

from databricks.feature_engineering import FeatureEngineeringClient

fe = FeatureEngineeringClient()
SOURCE = "main_prod.retail.user_features_gold"
FEATURE = "main_prod.retail.user_features"

try:
    fe.get_table(name=FEATURE)
    print(f"{FEATURE} already registered.")
except Exception:
    fe.create_table(
        name=FEATURE,
        primary_keys=["user_id", "feature_ts"],
        timeseries_column="feature_ts",
        df=spark.table(SOURCE),
        description="Per-user retail behavior features. Produced hourly by SDP.",
        tags={"owner": "retail-mlops", "domain": "customer_behavior"},
    )
    print(f"Registered {FEATURE}.")
