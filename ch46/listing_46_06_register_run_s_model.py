"""
Chapter 46, Listing 46.6 - Register a run's model to the UC registry. Creates a new version.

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


# Register a run's model to the UC registry. Creates a new version.
import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_registry_uri("databricks-uc")

RUN_ID   = "4e4a9f3b9a2d4f2a8b1e0c5c6a9d1b2e"   # from the training run
UC_NAME  = "main_prod.retail.recommender_model"

# Option A: declarative registration at log_model time (from 46.2).
#   mlflow.xgboost.log_model(..., registered_model_name=UC_NAME)
# This is the usual path; it creates the version as part of logging.

# Option B: register an existing run explicitly. Useful for promoting a
# previously-logged run that was not registered at log time.
registered = mlflow.register_model(
    model_uri=f"runs:/{RUN_ID}/model",
    name=UC_NAME,
)
print(f"Registered {UC_NAME} as version {registered.version}")

# Set metadata on the new version.
client = MlflowClient()
client.update_model_version(
    name=UC_NAME,
    version=registered.version,
    description=(
        "XGBoost ranker, 400 trees, max_depth=6. Trained on user_features "
        "as of 2026-04-22. NDCG@10 = 0.827 on held-out validation."
    ),
)
client.set_model_version_tag(
    name=UC_NAME, version=registered.version,
    key="algorithm", value="xgboost_ranker",
)
client.set_model_version_tag(
    name=UC_NAME, version=registered.version,
    key="training_data_date", value="2026-04-22",
)
