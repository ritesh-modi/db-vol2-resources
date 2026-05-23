"""
Chapter 48, Listing 48.10 - Combine the alias history with the training-run metadata for a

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


# Combine the alias history with the training-run metadata for a
# full forensic record.
from mlflow.tracking import MlflowClient
client = MlflowClient()

UC_NAME = "main_prod.retail.recommender_model"

def forensic_record(version: str) -> dict:
    mv  = client.get_model_version(name=UC_NAME, version=version)
    run = client.get_run(mv.run_id)
    return {
        "version":        version,
        "registered_at":  mv.creation_timestamp,
        "description":    mv.description,
        "tags":           mv.tags,
        "run_id":         mv.run_id,
        "experiment_id":  run.info.experiment_id,
        "train_params":   run.data.params,
        "train_metrics":  run.data.metrics,
        "train_tags":     run.data.tags,
    }

# Given the alias-move history above, build one record per recent version.
# Paste the resulting report straight into the post-mortem document.
for v in ["14", "15", "16"]:
    print(forensic_record(v))
