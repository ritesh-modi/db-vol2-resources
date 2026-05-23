"""
Chapter 43, Listing 43.12 - The full serving-layer bootstrap for the retail recommender.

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


# The full serving-layer bootstrap for the retail recommender.
# Runs as a job owned by the MLOps service principal.

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import (
    EndpointCoreConfigInput,
    ServedEntityInput,
    AutoCaptureConfigInput,
    AiGatewayGuardrails,
    AiGatewayGuardrailParameters,                  # real PII guardrail container
    AiGatewayGuardrailPiiBehavior,                 # real behavior wrapper
    AiGatewayGuardrailPiiBehaviorBehavior,         # real enum {BLOCK, MASK, NONE}
    AiGatewayRateLimit,
    AiGatewayRateLimitRenewalPeriod,
)

w = WorkspaceClient()  # authenticated via OAuth M2M through the MLOps SP.

ENDPOINT = "retail-recommender"

config = EndpointCoreConfigInput(
    name=ENDPOINT,
    served_entities=[
        ServedEntityInput(
            name="champion",
            # Alias resolution uses the "@alias" suffix on entity_name —
            # ServedEntityInput has no entity_alias field in databricks-sdk
            # 0.110.0.
            entity_name="main_prod.retail.recommender_model@champion",
            workload_size="Small",
            workload_type="CPU",
            scale_to_zero_enabled=False,        # storefront cannot tolerate cold start
            min_provisioned_concurrency=2,      # always-warm floor
            max_provisioned_concurrency=16,     # burst cap
        )
    ],
    auto_capture_config=AutoCaptureConfigInput(
        catalog_name="main_prod",
        schema_name="retail_ops",
        table_name_prefix="recommender_inference",
        enabled=True,
    ),
)

w.serving_endpoints.create_and_wait(name=ENDPOINT, config=config)

# Configure the gateway: PII masking + per-endpoint rate limit.
# PII behavior nests three levels deep — see 43.8 for the shape.
w.serving_endpoints.put_ai_gateway(
    name=ENDPOINT,
    guardrails=AiGatewayGuardrails(
        input=AiGatewayGuardrailParameters(
            pii=AiGatewayGuardrailPiiBehavior(
                behavior=AiGatewayGuardrailPiiBehaviorBehavior.MASK,
            ),
        ),
    ),
    rate_limits=[
        AiGatewayRateLimit(
            calls=500,
            renewal_period=AiGatewayRateLimitRenewalPeriod.PER_MINUTE,
            key="endpoint",
        ),
    ],
)

print(f"{ENDPOINT} deployed with guardrails, capture, and rate limit.")
