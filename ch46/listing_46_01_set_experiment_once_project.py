"""
Chapter 46, Listing 46.1 - Set up an experiment once per project. Subsequent runs attach to it.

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


# Set up an experiment once per project. Subsequent runs attach to it.
import mlflow

# Workspace-level experiment. Use this for shared team experiments.
mlflow.set_experiment("/Users/alice@contoso.com/retail_recommender")

# UC-scoped experiment. Recommended for production training: the
# experiment lives in a UC schema alongside the tables it trains on.
mlflow.set_registry_uri("databricks-uc")
mlflow.set_experiment("/Shared/retail_experiments/recommender")

# Start a run. The context manager auto-ends it, which is what you want.
with mlflow.start_run(run_name="2026-04-22_xgb_v3") as run:
    run_id = run.info.run_id
    print(f"Started run {run_id}")
    # ... training code goes here ...
