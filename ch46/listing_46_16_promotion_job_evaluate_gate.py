"""
Chapter 46, Listing 46.16 - Promotion job: evaluate, gate, promote.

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

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Promotion job: evaluate, gate, promote.
import mlflow
from mlflow.tracking import MlflowClient
client = MlflowClient()

UC_NAME = "main_prod.retail.recommender_model"

def evaluate_version(name: str, version: str) -> dict:
    with mlflow.start_run(run_name=f"gate_{name.split('.')[-1]}_v{version}"):
        result = mlflow.evaluate(
            model=f"models:/{name}/{version}",
            data=eval_df,
            targets="clicked",
            model_type="classifier",
        )
    return result.metrics

def promote_if_passes(new_version: str, alias: str = "prod",
                      min_auc_delta: float = -0.01):
    # Evaluate the new version.
    new_metrics = evaluate_version(UC_NAME, new_version)
    # Compare to whatever is currently @prod (if anything).
    try:
        current = client.get_model_version_by_alias(UC_NAME, alias)
        old_metrics = evaluate_version(UC_NAME, current.version)
        delta = new_metrics["roc_auc"] - old_metrics["roc_auc"]
        if delta < min_auc_delta:
            raise RuntimeError(
                f"Promotion blocked: AUC delta {delta:+.3f} below "
                f"threshold {min_auc_delta}."
            )
    except mlflow.exceptions.RestException:
        pass   # first-ever promotion, nothing to compare to
    client.set_registered_model_alias(UC_NAME, alias, new_version)
    print(f"Promoted v{new_version} to @{alias}")

promote_if_passes("13")
