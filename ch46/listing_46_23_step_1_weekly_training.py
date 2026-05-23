"""
Chapter 46, Listing 46.23 - Step 1: the weekly training job. Runs every Sunday at 02:00; writes a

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

# Step 1: the weekly training job. Runs every Sunday at 02:00; writes a
# new run to the experiment and a new version to the registry.

import mlflow
import mlflow.xgboost
from datetime import date
from sklearn.metrics import ndcg_score, roc_auc_score

mlflow.set_registry_uri("databricks-uc")
mlflow.set_experiment("/Shared/retail_experiments/recommender")

UC_NAME   = "main_prod.retail.recommender_model"
DATA_DATE = str(date.today())

with mlflow.start_run(run_name=f"weekly_{DATA_DATE}") as run:
    mlflow.log_input(
        mlflow.data.from_spark(
            spark.table("main_prod.retail.user_features"),
            table_name="main_prod.retail.user_features",
        ),
        context="training",
    )
    params = {"max_depth": 6, "learning_rate": 0.05, "n_estimators": 400,
              "subsample": 0.8, "objective": "rank:pairwise", "seed": 42}
    mlflow.log_params(params)

    model = train_xgb_ranker(X_train, y_train, group_train, params)
    preds = model.predict(X_val)
    metrics = {
        "ndcg_at_10": float(ndcg_score([y_val], [preds])),
        "val_auc":    float(roc_auc_score(y_val > 0, preds)),
    }
    mlflow.log_metrics(metrics)

    mlflow.xgboost.log_model(
        xgb_model=model,
        artifact_path="model",
        registered_model_name=UC_NAME,
        signature=mlflow.models.infer_signature(X_val, preds),
        input_example=X_val.iloc[:3],
    )
    mlflow.set_tag("owner", "retail-mlops")
    mlflow.set_tag("data_date", DATA_DATE)
    mlflow.set_tag("purpose", "weekly_training")
