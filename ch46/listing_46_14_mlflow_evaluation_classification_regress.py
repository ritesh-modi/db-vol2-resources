"""
Chapter 46, Listing 46.14 - MLflow Evaluation for a classification / regression model.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER A: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk
"""

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# MLflow Evaluation for a classification / regression model.
import mlflow
import pandas as pd

# Eval dataset as a pandas DataFrame with features + labels.
eval_df = spark.table("main_prod.retail.recommender_eval").toPandas()

with mlflow.start_run(run_name="eval_v12_2026_04_22"):
    result = mlflow.evaluate(
        model="models:/main_prod.retail.recommender_model@challenger",
        data=eval_df,
        targets="clicked",
        model_type="classifier",
        evaluators=["default"],          # default computes many built-in metrics
    )

# result.metrics is a dict of numeric metrics.
# Also logged as the run's metrics automatically.
print(result.metrics)
# {"accuracy_score": 0.812, "f1_score": 0.784, "roc_auc": 0.893, ...}

# result.artifacts are confusion matrices, PR curves, calibration plots.
print(list(result.artifacts))
