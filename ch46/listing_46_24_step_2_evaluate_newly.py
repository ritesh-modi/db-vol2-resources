"""
Chapter 46, Listing 46.24 - Step 2: evaluate the newly-registered version. Runs immediately after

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


# Step 2: evaluate the newly-registered version. Runs immediately after
# the training job. Writes an eval run and tags the version with the results.

from mlflow.tracking import MlflowClient
client = MlflowClient()

# Find the latest version just registered.
latest = sorted(
    client.search_model_versions(f"name='{UC_NAME}'"),
    key=lambda v: int(v.version), reverse=True,
)[0]
new_version = latest.version

with mlflow.start_run(run_name=f"eval_v{new_version}"):
    result = mlflow.evaluate(
        model=f"models:/{UC_NAME}/{new_version}",
        data=eval_df,
        targets="clicked",
        model_type="classifier",
    )
    metrics = result.metrics

# Tag the version with the eval results for later inspection.
for k, v in metrics.items():
    client.set_model_version_tag(UC_NAME, new_version, f"eval_{k}", f"{v:.4f}")

# Move the @challenger alias to the new version automatically.
client.set_registered_model_alias(UC_NAME, "challenger", new_version)
print(f"Version {new_version} evaluated and tagged as @challenger.")
