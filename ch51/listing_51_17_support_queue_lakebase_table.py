"""
Chapter 51, Listing 51.17 - The support queue is a Lakebase table the support app reads from.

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


# The support queue is a Databricks online table the support app reads from.
# A small job publishes the SDP output to the online store continuously.
#
# Real SDK shape (databricks-feature-engineering):
#
#   * `LakebaseOnlineStoreSpec` does not exist. The feature-engineering
#     SDK exposes 5 cloud-vendor spec classes (`AmazonDynamoDBSpec`,
#     `AmazonRdsMySqlSpec`, `AzureCosmosDBSpec`, `AzureMySqlSpec`,
#     `AzureSqlServerSpec`) plus a Databricks-managed online-store entity
#     `DatabricksOnlineStore(name, capacity, read_replica_count, ...)`.
#     Use the latter for what the chapter calls "Lakebase".
#
#   * `publish_table(name=..., ...)` is wrong. The real kwargs are
#     `source_table_name=` and `online_table_name=`. The publish_mode
#     argument is on `publish_table`, not on the store spec.
#
#   * Step 1: create (or reference) the online store.
#   * Step 2: publish the source UC table into it.

from databricks.feature_engineering import FeatureEngineeringClient
from databricks.ml_features.entities.online_store import DatabricksOnlineStore

fe = FeatureEngineeringClient()

# 1) Provision a Databricks-managed online store if you don't already have
# one. Capacity sizes are t-shirt strings ("CU_1", "CU_2", "CU_4", ...).
# Idempotent — if a store of this name exists, this returns it.
store = fe.create_online_store(
    online_store=DatabricksOnlineStore(
        name="retail_support",
        capacity="CU_1",
    ),
)

# 2) Publish the SDP output table to the online store. publish_mode
# "CONTINUOUS" runs a streaming sync; "TRIGGERED" runs a single batch.
fe.publish_table(
    source_table_name = "main_prod.retail.support_queue_escalations",
    online_table_name = "main_prod.retail.support_queue_escalations_online",
    online_store      = store,
    publish_mode      = "CONTINUOUS",
)

# The support team's Databricks App reads from the online table. Every
# escalation shows up within seconds of the review landing. Chapter 47
# covers the publish mechanics; the point here is that the Agent Bricks
# pipeline slots into the rest of the platform without any extra plumbing.
