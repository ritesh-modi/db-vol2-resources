"""
Chapter 47, Listing 47.3 - Three ways to read the same feature table.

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

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# Three ways to read the same feature table.

# 1) As plain SQL. Exploration, ad-hoc queries, dashboards.
spark.table("main_prod.retail.user_features").show(5)

# 2) Through the Feature Engineering client. For training-time lookups
#    with point-in-time joins.
from databricks.feature_engineering import FeatureLookup
lookups = [FeatureLookup(
    table_name="main_prod.retail.user_features",
    feature_names=["orders_30d", "spend_30d", "days_since_last_order"],
    lookup_key="user_id",
    timestamp_lookup_key="event_ts",        # from the training labels
)]
# Section 47.4 covers this pattern in depth.

# 3) At inference time, via the online mirror. Sub-10ms reads.
#    Section 47.7 builds the mirror and shows the call from an endpoint.

# Describe: tells you everything registered about the table.
from databricks.feature_engineering import FeatureEngineeringClient
fe = FeatureEngineeringClient()
info = fe.get_table(name="main_prod.retail.user_features")
print(info.primary_keys)       # ['user_id']
print(info.timestamp_keys)     # ['feature_ts']
print(info.tags)
print(info.features)           # list of feature metadata
