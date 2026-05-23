"""
Chapter 54, Listing 54.3 - Feature Store: register, merge, publish to Lakebase.

Runs as a Databricks notebook or Lakeflow Jobs task. Refreshes hourly.
Builds a point-in-time-correct user-behavior feature table from
gold_user_daily_activity (listing 54.2), registers the table in Unity
Catalog Feature Store if it does not yet exist, MERGEs the new rows,
and publishes to Lakebase for sub-millisecond online reads by the
recommender endpoint.

The chapter body shows the publish contract; the
`build_user_features_from_gold` helper is described in prose. A minimal
reference implementation is included below the main flow so this file
can be imported and executed end-to-end against a test workspace.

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

from databricks.feature_engineering import FeatureEngineeringClient
# Real SDK shape: `LakebaseOnlineStoreSpec` does not exist in the
# feature-engineering SDK. The feature-engineering module exposes 5
# cloud-vendor spec classes (Amazon DynamoDB, Amazon RDS MySQL, Azure
# Cosmos DB, Azure MySQL, Azure SQL Server). For Databricks-managed
# online storage (the product called Lakebase), the right entity is
# `DatabricksOnlineStore` from `databricks.ml_features.entities`.
from databricks.ml_features.entities.online_store import DatabricksOnlineStore
from pyspark.sql import functions as F

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


def build_user_features_from_gold(spark):
    """Compute user-behavior features from gold_user_daily_activity.

    Returns a DataFrame with (user_id, feature_ts, orders_30d, spend_30d,
    days_since_last_order, top_category_90d, lifetime_spend). The
    chapter prose describes the shape; this implementation keeps the
    window logic minimal and matches the columns the training job
    (listing 54.4) looks up.
    """
    activity = spark.table("main_prod.retail.gold_user_daily_activity")
    now = F.current_timestamp()

    last_30 = activity.filter(F.datediff(F.current_date(), "activity_date") <= 30)
    totals = (
        last_30.groupBy("user_id")
        .agg(
            F.sum("orders_count").alias("orders_30d"),
            F.sum("spend_inr").alias("spend_30d"),
        )
    )
    last_order = (
        activity.filter(F.col("orders_count") > 0)
        .groupBy("user_id")
        .agg(F.max("activity_date").alias("last_order_date"))
        .withColumn("days_since_last_order",
                    F.datediff(F.current_date(), "last_order_date"))
        .select("user_id", "days_since_last_order")
    )
    # top_category_90d and lifetime_spend are computed from upstream
    # tables in the full pipeline; included as nulls here so the schema
    # matches the training-job FeatureLookup.
    features = (
        totals.join(last_order, "user_id", "left")
        .withColumn("top_category_90d", F.lit(None).cast("string"))
        .withColumn("lifetime_spend",   F.lit(None).cast("double"))
        .withColumn("feature_ts",       now)
        .select("user_id", "feature_ts", "orders_30d", "spend_30d",
                "days_since_last_order", "top_category_90d",
                "lifetime_spend")
    )
    return features


# Build, register, and publish the user-behavior feature table.
# Runs hourly; feeds both training (offline) and serving (online).

fe = FeatureEngineeringClient()

# Compute features. Uses gold_user_daily_activity + product preferences.
user_features = build_user_features_from_gold(spark)

# Register (idempotent; no-op if already exists).
try:
    fe.get_table("main_prod.retail.user_features")
except Exception:
    fe.create_table(
        name="main_prod.retail.user_features",
        primary_keys=["user_id"],
        timestamp_keys=["feature_ts"],
        df=user_features,
        description="Per-user behavior features; refreshed hourly.",
        tags={"owner": "retail-mlops", "domain": "user_behavior"},
    )

# Merge new rows.
fe.write_table(
    name="main_prod.retail.user_features",
    df=user_features,
    mode="merge",
)

# Publish to a Databricks-managed online store ("Lakebase") for online
# reads. Real SDK shape: `publish_table` uses `source_table_name=` and
# `online_table_name=` (not `name=`); `publish_mode` is on `publish_table`
# itself, not on the store spec. The store spec is `DatabricksOnlineStore(
# name, capacity, ...)`. Capacity strings are "CU_1", "CU_2", "CU_4", ...
store = fe.create_online_store(
    online_store=DatabricksOnlineStore(name="retail_online", capacity="CU_1"),
)
fe.publish_table(
    source_table_name = "main_prod.retail.user_features",
    online_table_name = "main_prod.retail.user_features_online",
    online_store      = store,
    publish_mode      = "CONTINUOUS",
)
