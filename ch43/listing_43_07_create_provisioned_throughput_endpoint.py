"""
Chapter 43, Listing 43.7 - Create a Provisioned Throughput endpoint backed by a hosted Llama model.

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


# Create a Provisioned Throughput endpoint backed by a hosted Llama model.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import (
    EndpointCoreConfigInput,
    ServedEntityInput,
)

w = WorkspaceClient()

pt_config = EndpointCoreConfigInput(
    name="retail-llm-pt",
    served_entities=[
        ServedEntityInput(
            name="llama-3-3-70b",
            entity_name="system.ai.meta_llama_3_3_70b_instruct",
            entity_version="1",
            min_provisioned_throughput=3800,   # tokens per second, min floor
            max_provisioned_throughput=15200,  # tokens per second, autoscale cap
            scale_to_zero_enabled=False,       # PT does not scale to zero
        )
    ],
)

w.serving_endpoints.create_and_wait(
    name="retail-llm-pt",
    config=pt_config,
)
