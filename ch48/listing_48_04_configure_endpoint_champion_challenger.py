"""
Chapter 48, Listing 48.4 - Configure the endpoint for a champion-and-challenger run.

Extracted from the chapter generator script. This version uses the
shipped Databricks SDK (verified against `inspect.signature` on
`databricks.sdk.service.serving.ServingEndpointsAPI` as of May 2026):

  - The method is `serving_endpoints.update_config(name=..., ...)`,
    NOT `client.update_endpoint(endpoint=..., config={...})`.
  - kwargs are spread directly: `served_entities=`, `traffic_config=`,
    `auto_capture_config=` — not nested inside a `config={...}` dict.
  - ServedEntityInput has no `entity_alias` field; the caller must
    resolve aliases to concrete versions via the MLflow registry
    client first and pass `entity_version=...`.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first.

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-sdk mlflow
"""

from _setup_chapter import bootstrap
bootstrap()

# Configure the endpoint for a champion-and-challenger run.
# v14 is the current champion (90% of traffic).
# v15 is the challenger (10%), promoted to @challenger just before this.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import (
    EndpointCoreConfigInput,
    ServedEntityInput,
    TrafficConfig, Route,
    AutoCaptureConfigInput,
)
from mlflow.tracking import MlflowClient

UC_NAME = "main_prod.retail.recommender_model"

# Resolve the two aliases to concrete versions; serving_endpoints
# does not accept aliases.
mc = MlflowClient(registry_uri="databricks-uc")
champion_v   = mc.get_model_version_by_alias(name=UC_NAME, alias="prod").version
challenger_v = mc.get_model_version_by_alias(name=UC_NAME, alias="challenger").version

w = WorkspaceClient()
w.serving_endpoints.update_config(
    name="retail-recommender",
    served_entities=[
        ServedEntityInput(
            name="champion",
            entity_name=UC_NAME,
            entity_version=champion_v,
            workload_size="Small",
            workload_type="CPU",
            scale_to_zero_enabled=False,
            min_provisioned_concurrency=2,
            max_provisioned_concurrency=16,
        ),
        ServedEntityInput(
            name="challenger",
            entity_name=UC_NAME,
            entity_version=challenger_v,
            workload_size="Small",
            workload_type="CPU",
            scale_to_zero_enabled=False,
            min_provisioned_concurrency=1,
            max_provisioned_concurrency=4,
        ),
    ],
    traffic_config=TrafficConfig(routes=[
        Route(served_model_name="champion",   traffic_percentage=90),
        Route(served_model_name="challenger", traffic_percentage=10),
    ]),
    # Every request lands in the inference table, tagged with which
    # served entity answered. That is how Section 48.3's analysis
    # query knows which rows belong to which arm of the test.
    auto_capture_config=AutoCaptureConfigInput(
        enabled=True,
        catalog_name="main_prod",
        schema_name="retail_ops",
        table_name_prefix="recommender_inference",
    ),
)
