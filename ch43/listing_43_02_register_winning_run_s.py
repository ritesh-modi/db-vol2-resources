"""
Chapter 43, Listing 43.2 - Register the winning run's model to Unity Catalog.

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


# Register the winning run's model to Unity Catalog.
# Chapter 46 covers MLflow and the registry in depth; this snippet is the
# minimum needed to make the model servable.
import mlflow
from mlflow import MlflowClient

mlflow.set_registry_uri("databricks-uc")

RUN_ID   = "4e4a9f3b9a2d4f2a8b1e0c5c6a9d1b2e"
UC_NAME  = "main_prod.retail.recommender_model"

model_uri = f"runs:/{RUN_ID}/model"
registered = mlflow.register_model(model_uri=model_uri, name=UC_NAME)

# Mark this new version as the production candidate using an alias.
# Aliases are the modern replacement for the old stage names.
client = MlflowClient()
client.set_registered_model_alias(
    name=UC_NAME,
    alias="champion",
    version=registered.version,
)
print(f"Registered {UC_NAME} version {registered.version} as @champion.")
