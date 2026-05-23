"""
Chapter 47, Listing 47.16 - jobs/publish_online — job-form of Listing 47.9.

Uses the same `DatabricksOnlineStore` + `fe.publish_table(source_table_name=...)`
pattern as 47.9; the fictional `LakebaseOnlineStoreSpec` import and the
`publish_table(name=...)` kwarg have been replaced with the shipped API.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first.

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-feature-engineering databricks-sdk
"""

from _setup_chapter import bootstrap
bootstrap()

# jobs/publish_online.py — publishes the feature table to Lakebase
# every time the producer-job finishes a sync. Idempotent on repeated runs.

from databricks.feature_engineering import FeatureEngineeringClient, DatabricksOnlineStore

fe = FeatureEngineeringClient()

store = fe.create_online_store(
    DatabricksOnlineStore(name="retail_online", capacity="CU_1")
)

fe.publish_table(
    source_table_name="main_prod.retail.user_features",
    online_store=store,
    publish_mode="CONTINUOUS",
    streaming=True,
)
