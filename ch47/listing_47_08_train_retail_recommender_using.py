"""
Chapter 47, Listing 47.8 - Train the retail recommender using features from the store.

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

# Train the retail recommender using features from the store.
# The MLflow flavor is XGBoost (from Chapter 46); the difference is that
# the training set is built through the feature store and the model is
# logged with a feature spec so serving can hydrate features by user_id.

import mlflow
import mlflow.xgboost
from databricks.feature_engineering import FeatureEngineeringClient, FeatureLookup

fe = FeatureEngineeringClient()
mlflow.set_experiment("/Shared/retail_experiments/recommender")

labels = spark.table("main_prod.retail.click_events_labeled")

lookups = [
    FeatureLookup(
        table_name="main_prod.retail.user_features",
        feature_names=["orders_30d", "spend_30d",
                       "days_since_last_order", "top_category_90d"],
        lookup_key="user_id",
        timestamp_lookup_key="event_ts",
    ),
    FeatureLookup(
        table_name="main_prod.retail.product_features",
        feature_names=["product_price", "days_since_stocked"],
        lookup_key="product_id",
        timestamp_lookup_key="event_ts",
    ),
]

with mlflow.start_run(run_name="recommender_with_features") as run:
    training_set = fe.create_training_set(
        df=labels,
        feature_lookups=lookups,
        label="clicked",
        exclude_columns=["event_ts"],
    )
    training_df = training_set.load_df().toPandas()

    X = training_df.drop(columns=["clicked", "user_id", "product_id"])
    y = training_df["clicked"]

    model = train_xgb(X, y)                   # your training function

    # log_model the Feature Engineering way: the model is packaged WITH
    # the feature spec, so the endpoint knows how to look up features
    # given just user_id and product_id at serving time.
    fe.log_model(
        model=model,
        artifact_path="model",
        flavor=mlflow.xgboost,
        training_set=training_set,
        registered_model_name="main_prod.retail.recommender_model",
    )

    mlflow.log_metric("val_auc", evaluate(model, X_val, y_val))
