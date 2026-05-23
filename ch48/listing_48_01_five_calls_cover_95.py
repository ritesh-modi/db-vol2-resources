"""
Chapter 48, Listing 48.1 - The five calls that cover 95% of alias operations.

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


# The five calls that cover 95% of alias operations.
from mlflow.tracking import MlflowClient
client = MlflowClient()

UC_NAME = "main_prod.retail.recommender_model"

# 1) Set an alias to point at a specific version. The promotion.
client.set_registered_model_alias(
    name=UC_NAME, alias="prod", version="14",
)

# 2) Read what version an alias points at. Callers use this.
mv = client.get_model_version_by_alias(name=UC_NAME, alias="prod")
print(f"@prod -> v{mv.version}")

# 3) Read the model URI that a caller would load.
#    Every training job, endpoint, notebook uses this pattern.
model_uri = f"models:/{UC_NAME}@prod"
# model_uri = "models:/main_prod.retail.recommender_model@prod"

# 4) Delete an alias when it is no longer needed.
client.delete_registered_model_alias(name=UC_NAME, alias="canary")

# 5) List every alias on a model. For audit and reporting.
m = client.get_registered_model(name=UC_NAME)
for alias, version in m.aliases.items():
    print(f"@{alias} -> v{version}")
# @prod -> 14
# @staging -> 15
# @dev -> 16
