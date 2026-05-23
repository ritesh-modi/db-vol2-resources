"""
Chapter 43, Listing 43.3 - Create (or update) the serving endpoint via the Python SDK.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk

NOTE: this listing provisions or calls managed cloud resources
(endpoints, monitors, feature tables, vector indexes, or similar).
Expect cost for anything long-lived; clean up after use.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Create (or update) the serving endpoint via the Python SDK.
# Requires the workspace to have serving enabled and the principal to
# have permission to create endpoints.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import (
    EndpointCoreConfigInput,
    ServedEntityInput,
    AutoCaptureConfigInput,
)

w = WorkspaceClient()

endpoint_config = EndpointCoreConfigInput(
    name="retail-recommender",
    served_entities=[
        ServedEntityInput(
            name="champion",
            # Alias resolution uses the "@alias" suffix on entity_name —
            # `ServedEntityInput` has no `entity_alias` field (verified
            # against databricks-sdk 0.110.0). Drop entity_version entirely;
            # the suffix tells UC which version to bind.
            entity_name="main_prod.retail.recommender_model@champion",
            workload_size="Small",                # Small/Medium/Large t-shirt sizes
            workload_type="CPU",                  # CPU or GPU_SMALL/MEDIUM/LARGE
            scale_to_zero_enabled=True,
            min_provisioned_concurrency=0,
            max_provisioned_concurrency=16,
        )
    ],
    auto_capture_config=AutoCaptureConfigInput(
        catalog_name="main_prod",
        schema_name="retail_ops",
        table_name_prefix="recommender_inference",
        enabled=True,
    ),
)

w.serving_endpoints.create_and_wait(
    name="retail-recommender",
    config=endpoint_config,
)
print("Endpoint retail-recommender is READY.")
