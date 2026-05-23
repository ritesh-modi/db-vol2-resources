"""
Chapter 46, Listing 46.10 - Set and search tags on model versions.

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


# Set and search tags on model versions.
from mlflow.tracking import MlflowClient
client = MlflowClient()

UC_NAME = "main_prod.retail.recommender_model"

# Mark v12 as passing the legal review for restricted audiences.
client.set_model_version_tag(UC_NAME, "12", "legal_review", "passed")
client.set_model_version_tag(UC_NAME, "12", "legal_review_date", "2026-04-18")
client.set_model_version_tag(UC_NAME, "12", "legal_reviewer",    "compliance-team")

# Mark v13 as failing a specific slice of the eval set (slice regression).
client.set_model_version_tag(UC_NAME, "13", "slice_regression",  "mobile_users")

# Search by tag: find every version that has passed legal review.
approved = [
    v for v in client.search_model_versions(f"name='{UC_NAME}'")
    if v.tags.get("legal_review") == "passed"
]
print([v.version for v in approved])

# Combine tag search with alias promotion: only promote a version that
# has a specific compliance tag. This is what the MLOps job in Chapter 48
# does to guarantee no uncompliant version reaches @prod.
def promote_if_approved(name: str, version: str, alias: str):
    v = client.get_model_version(name, version)
    if v.tags.get("legal_review") != "passed":
        raise RuntimeError(f"v{version} has not passed legal review; refusing to promote.")
    client.set_registered_model_alias(name, alias, version)
    return v
