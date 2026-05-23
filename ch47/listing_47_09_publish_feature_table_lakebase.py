"""
Chapter 47, Listing 47.9 - Publish the feature table to a Lakebase online store.

The chapter's original draft used a `LakebaseOnlineStoreSpec` import and
called `fe.publish_table(name=..., online_store=LakebaseOnlineStoreSpec(...))`.
Neither exists in the shipped `databricks-feature-engineering`. The real
shape is:

  1. Provision a `DatabricksOnlineStore` once with `fe.create_online_store(...)`.
  2. Call `fe.publish_table(source_table_name=..., online_store=...)`
     with that handle. Note the kwarg is `source_table_name`, NOT `name`;
     the chapter's `name=` is silently dropped by `**kwargs` and surfaces
     later as "feature data table could not be found".

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first.

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-feature-engineering databricks-sdk
"""

from _setup_chapter import bootstrap
bootstrap()

from databricks.feature_engineering import FeatureEngineeringClient
from databricks.feature_engineering import DatabricksOnlineStore

fe = FeatureEngineeringClient()

# 1) Create (or look up) the online store. One store can back many
# published feature tables; run this once per environment.
store = fe.create_online_store(
    DatabricksOnlineStore(
        name="retail_online",
        capacity="CU_1",      # capacity unit; tune per concurrency
    )
)

# 2) Publish the feature table into it. Continuous publish keeps the
# online mirror within seconds of the offline Delta.
fe.publish_table(
    source_table_name="main_prod.retail.user_features",
    online_store=store,
    publish_mode="CONTINUOUS",
    streaming=True,
)

# After publish_table, a model-serving endpoint logged via fe.log_model
# hydrates features at request time using just the key columns. See
# Listing 47.10 for the serving-side query pattern.
