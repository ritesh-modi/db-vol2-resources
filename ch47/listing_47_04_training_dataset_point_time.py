"""
Chapter 47, Listing 47.4 - A training dataset with point-in-time correctness.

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

# A training dataset with point-in-time correctness.
# The labels sit in a table with one row per event (click, purchase,
# churn outcome). Each row carries the event_ts of when the event
# happened. The Feature Engineering client joins the feature table at
# that timestamp and hands back a training DataFrame you can fit directly.

from databricks.feature_engineering import (
    FeatureEngineeringClient,
    FeatureLookup,
)

fe = FeatureEngineeringClient()

# The labels table: one row per training example. Columns include at
# minimum the entity key (user_id), the label (clicked), and event_ts.
labels = spark.table("main_prod.retail.click_events_labeled")
# Columns: user_id, product_id, clicked (0/1), event_ts (TIMESTAMP)

# Declare the feature lookups. The timestamp_lookup_key is what makes
# the join point-in-time correct.
lookups = [
    FeatureLookup(
        table_name="main_prod.retail.user_features",
        feature_names=[
            "orders_30d",
            "spend_30d",
            "days_since_last_order",
            "top_category_90d",
        ],
        lookup_key="user_id",
        timestamp_lookup_key="event_ts",    # <-- the leakage guard
    ),
    FeatureLookup(
        table_name="main_prod.retail.product_features",
        feature_names=["product_price", "days_since_stocked"],
        lookup_key="product_id",
        timestamp_lookup_key="event_ts",
    ),
]

# Build the training set. Under the hood this becomes a per-row
# `feature_ts <= event_ts` join that returns the latest row at or
# before each label's time.
training_set = fe.create_training_set(
    df=labels,
    feature_lookups=lookups,
    label="clicked",
    exclude_columns=["event_ts"],           # keep features, drop join keys
)

training_df = training_set.load_df()
print(training_df.columns)
# ['user_id', 'product_id', 'clicked',
#  'orders_30d', 'spend_30d', 'days_since_last_order', 'top_category_90d',
#  'product_price', 'days_since_stocked']
