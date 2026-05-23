"""
Chapter 46, Listing 46.26 - Step 4: the serving endpoint. Created once; pointed at @prod so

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


# Step 4: the serving endpoint. Created once; pointed at @prod so
# promotions do not require redeploys.

import mlflow.deployments
client = mlflow.deployments.get_deploy_client("databricks")

ENDPOINT = "retail-recommender"

if not any(e["name"] == ENDPOINT for e in client.list_endpoints()):
    client.create_endpoint(
        name=ENDPOINT,
        config={
            "served_entities": [{
                "name": "prod",
                "entity_name":   UC_NAME,
                "entity_alias":  "prod",
                "workload_size": "Small",
                "workload_type": "CPU",
                "scale_to_zero_enabled": False,
            }],
            "auto_capture_config": {
                "catalog_name":      "main_prod",
                "schema_name":       "retail_ops",
                "table_name_prefix": "recommender_inference",
                "enabled":           True,
            },
        },
    )
    print(f"Endpoint {ENDPOINT} created.")
