"""
Chapter 46, Listing 46.20 - Rollback a bad promotion. One line. Seconds to propagate.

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


# Rollback a bad promotion. One line. Seconds to propagate.
from mlflow.tracking import MlflowClient
client = MlflowClient()

UC_NAME = "main_prod.retail.recommender_model"

# Check what's live right now.
current = client.get_model_version_by_alias(UC_NAME, "prod")
print(f"Currently @prod: v{current.version}, set on {current.last_updated_timestamp}")

# Find the previous version via the audit history.
history = sorted(
    client.search_model_versions(f"name='{UC_NAME}'"),
    key=lambda v: int(v.version), reverse=True,
)
previous = next(v for v in history if v.version != current.version)
print(f"Previous version: v{previous.version}")

# Roll back by moving the alias.
client.set_registered_model_alias(UC_NAME, "prod", previous.version)
print(f"Rolled back @prod to v{previous.version}")

# Mark the bad version so it is not promoted again.
client.set_model_version_tag(UC_NAME, current.version,
                             "incident", "2026-04-22_bad_ranking")
client.set_model_version_tag(UC_NAME, current.version,
                             "do_not_promote", "true")
