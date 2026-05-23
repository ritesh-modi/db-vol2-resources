"""
Chapter 51, Listing 51.10 - Deploy the Brick. One call; the endpoint shows up in the Serving UI.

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


# Deploy the Brick.
#
# Real SDK shape: there is no `brick.deploy(...)` method on `CustomLlm`.
# The Agent Bricks tuning loop deploys a Model Serving endpoint
# automatically when `start_optimize` finishes — the endpoint name lands
# in `brick.endpoint_name` (also visible on the Serving page). The chapter's
# elaborate `deploy(endpoint_name=..., workload_size=..., auto_capture_config=...)`
# call is fictional; you pick those settings either through the Agent
# Bricks UI (which calls into the Serving endpoint config under the hood)
# or by editing the auto-created endpoint directly via
# `w.serving_endpoints.update_config(...)` AFTER deployment.

import time
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.agentbricks import State
from databricks.sdk.service.serving import AutoCaptureConfigInput
w = WorkspaceClient()

# 1. Make sure the brick has finished optimizing.
w.agent_bricks.start_optimize(name="retail-sentiment-classifier")
while True:
    brick = w.agent_bricks.get_custom_llm(name="retail-sentiment-classifier")
    print(f"  state: {brick.optimization_state}")
    if brick.optimization_state in (State.COMPLETED, State.FAILED, State.CANCELLED):
        break
    time.sleep(30)

# 2. The brick's endpoint is auto-created. Read its name + verify it's READY.
endpoint = w.serving_endpoints.get(name=brick.endpoint_name)
print(f"endpoint: {endpoint.name}")
print(f"state:    {endpoint.state}")

# 3. Optional: post-deploy customizations like auto-capture for inference
#    logging. These go through the standard serving SDK.
w.serving_endpoints.update_config(
    name=endpoint.name,
    auto_capture_config=AutoCaptureConfigInput(
        catalog_name      = "main_prod",
        schema_name       = "retail_ops",
        table_name_prefix = "retail_sentiment_inference",
        enabled           = True,
    ),
)
