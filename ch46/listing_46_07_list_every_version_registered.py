"""
Chapter 46, Listing 46.7 - List every version of a registered model, sorted newest first.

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


# List every version of a registered model, sorted newest first.
from mlflow.tracking import MlflowClient
client = MlflowClient()

UC_NAME = "main_prod.retail.recommender_model"

for v in client.search_model_versions(f"name='{UC_NAME}'"):
    print(f"v{v.version:>3}  {v.creation_timestamp}  "
          f"{v.tags.get('algorithm','?')}  "
          f"source_run={v.run_id}")

# Get a specific version's metadata.
mv = client.get_model_version(name=UC_NAME, version="12")
print(mv.description, mv.tags)

# Fetch the underlying run to pull back training-time context.
run = client.get_run(mv.run_id)
print("NDCG@10:", run.data.metrics.get("ndcg_at_10"))
print("data_date:", run.data.tags.get("data_date"))
