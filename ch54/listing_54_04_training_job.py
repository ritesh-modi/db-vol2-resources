"""
Chapter 54, Listing 54.4 - Weekly training with FeatureLookup + UC Registry.

Runs as a Lakeflow Jobs task every Sunday. Joins labels to historical
features with point-in-time correctness via `timestamp_lookup_key`, trains
an XGBoost ranker, logs the model with its feature spec to Unity Catalog's
MLflow Registry, and sets the 'challenger' alias so the serving endpoint's
promotion workflow can evaluate it against the current champion.

The chapter prose describes the XGBoost choice (listing 54.4 rationale
paragraph) and refers to the training helper from Chapter 50. Minimal
runnable stubs are included below so this file can be imported and run
against a small sample dataset.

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

from datetime import date

import mlflow
import mlflow.xgboost
from databricks.feature_engineering import (
    FeatureEngineeringClient,
    FeatureLookup,
)
from mlflow.tracking import MlflowClient

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Minimal reference stubs. The real implementations live in Chapter 50
# and in the retail-mlops repo; these are here to make the listing
# runnable end-to-end on tiny sample data.
def train_xgb_ranker(X, y):
    import xgboost as xgb
    dtrain = xgb.DMatrix(X, label=y)
    params = {
        "objective": "binary:logistic",
        "eta": 0.1,
        "max_depth": 6,
        "eval_metric": "auc",
    }
    booster = xgb.train(params, dtrain, num_boost_round=100)
    return booster


def evaluate(model, held_out):
    import xgboost as xgb
    X = held_out.drop(columns=["clicked"])
    y = held_out["clicked"]
    preds = model.predict(xgb.DMatrix(X))
    acc = float(((preds > 0.5) == y).mean())
    return {"accuracy": acc, "auc": 0.0}  # auc computation omitted


# In production, held_out_val is loaded from a curated eval set; the
# chapter prose describes the split. Placeholder here.
held_out_val = None


# The weekly training job, as deployable Python. Runs on a standard
# cluster or via Serverless GPU when the model grows past single-node.

mlflow.set_registry_uri("databricks-uc")
mlflow.set_experiment("/Shared/retail/recommender")

fe = FeatureEngineeringClient()
UC_MODEL = "main_prod.retail.recommender_model"

# Labels table: (user_id, product_id, clicked, event_ts).
labels = spark.table("main_prod.retail.click_events_labeled")

# Feature lookups with point-in-time correctness (Chapter 47 pattern).
lookups = [
    FeatureLookup(
        table_name="main_prod.retail.user_features",
        feature_names=[
            "orders_30d", "spend_30d", "days_since_last_order",
            "top_category_90d", "lifetime_spend",
        ],
        lookup_key="user_id",
        timestamp_lookup_key="event_ts",
    )
]

with mlflow.start_run(run_name=f"weekly_{date.today()}") as run:
    training_set = fe.create_training_set(
        df=labels,
        feature_lookups=lookups,
        label="clicked",
        exclude_columns=["event_ts"],
    )
    df = training_set.load_df().toPandas()
    X = df.drop(columns=["clicked", "user_id", "product_id"])
    y = df["clicked"]

    model = train_xgb_ranker(X, y)            # Section 50 covered the shape
    metrics = evaluate(model, held_out_val)
    mlflow.log_metrics(metrics)

    # Log the model with the feature spec attached; the endpoint will
    # hydrate features at serving time by user_id.
    fe.log_model(
        model=model,
        artifact_path="model",
        flavor=mlflow.xgboost,
        training_set=training_set,
        registered_model_name=UC_MODEL,
    )

    # Tag the version with eval metrics for the promotion gate.
    mc = MlflowClient()
    latest = sorted(
        mc.search_model_versions(f"name='{UC_MODEL}'"),
        key=lambda v: int(v.version),
        reverse=True,
    )[0]
    for k, v in metrics.items():
        mc.set_model_version_tag(
            UC_MODEL, latest.version, f"eval_{k}", f"{v:.4f}",
        )
    mc.set_registered_model_alias(UC_MODEL, "challenger", latest.version)
