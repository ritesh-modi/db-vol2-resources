"""
Chapter 46, Listing 46.17 - Deploy, update, query, delete via MLflow Deployments.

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


# Deploy, update, query, delete via MLflow Deployments.
import mlflow.deployments

client = mlflow.deployments.get_deploy_client("databricks")

# Create a serving endpoint pointing at @prod of the registered model.
client.create_endpoint(
    name="retail-recommender",
    config={
        "served_entities": [{
            "name": "prod",
            "entity_name":   "main_prod.retail.recommender_model",
            "entity_alias":  "prod",
            "workload_size": "Small",
            "workload_type": "CPU",
            "scale_to_zero_enabled": False,
        }],
    },
)

# Invoke it. The input shape matches the model's MLflow signature.
resp = client.predict(
    endpoint="retail-recommender",
    inputs={"dataframe_records": [{"customer_id": "cust_00421"}]},
)
print(resp)

# Update: point the endpoint at a new version by moving the alias, then
# the endpoint is already pointing there; no update call needed. For a
# config change (workload size, concurrency), call update_endpoint.
client.update_endpoint(
    endpoint="retail-recommender",
    config={"served_entities": [{
        "name": "prod",
        "entity_name":  "main_prod.retail.recommender_model",
        "entity_alias": "prod",
        "workload_size": "Medium",
        "workload_type": "CPU",
    }]},
)

# Delete when no longer needed.
client.delete_endpoint(endpoint="retail-recommender")
