"""
Chapter 46, Listing 46.8 - Set, move, and query aliases on a registered model.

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


# Set, move, and query aliases on a registered model.
from mlflow.tracking import MlflowClient
client = MlflowClient()

UC_NAME = "main_prod.retail.recommender_model"

# Set an alias to point at version 12. This is the promotion.
client.set_registered_model_alias(
    name=UC_NAME, alias="champion", version="12",
)

# Several aliases can point at different versions at the same time:
client.set_registered_model_alias(UC_NAME, "challenger", "13")  # new candidate
client.set_registered_model_alias(UC_NAME, "prod", "12")        # live
client.set_registered_model_alias(UC_NAME, "canary", "13")      # 5% traffic

# Read back: which version does each alias point at?
for alias in ["prod", "champion", "challenger", "canary"]:
    try:
        v = client.get_model_version_by_alias(UC_NAME, alias)
        print(f"@{alias:12}  ->  v{v.version}")
    except Exception:
        print(f"@{alias:12}  ->  not set")

# Rollback: move @prod back to v11 if v12 misbehaves.
client.set_registered_model_alias(UC_NAME, "prod", "11")

# Remove an alias when it is no longer needed.
client.delete_registered_model_alias(UC_NAME, "canary")
