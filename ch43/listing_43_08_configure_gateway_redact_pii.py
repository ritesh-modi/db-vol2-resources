"""
Chapter 43, Listing 43.8 - Configure the gateway to redact PII on a serving endpoint.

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


# Configure the gateway to redact PII on a serving endpoint.
# Permissions: the operator needs CAN_MANAGE on the endpoint.
#
# Real SDK shape (databricks-sdk 0.110.0): PII behavior is a three-level
# nest under `AiGatewayGuardrails`:
#   AiGatewayGuardrails(input=..., output=...)
#     └─ AiGatewayGuardrailParameters(pii=..., invalid_keywords=..., safety=..., valid_topics=...)
#         └─ AiGatewayGuardrailPiiBehavior(behavior=...)
#             └─ AiGatewayGuardrailPiiBehaviorBehavior.{BLOCK, MASK, NONE}
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import (
    AiGatewayGuardrails,
    AiGatewayGuardrailParameters,
    AiGatewayGuardrailPiiBehavior,
    AiGatewayGuardrailPiiBehaviorBehavior,
)

w = WorkspaceClient()

BLOCK_PII = AiGatewayGuardrailParameters(
    pii=AiGatewayGuardrailPiiBehavior(
        behavior=AiGatewayGuardrailPiiBehaviorBehavior.BLOCK,
    ),
)

w.serving_endpoints.put_ai_gateway(
    name="retail-llm-pt",
    guardrails=AiGatewayGuardrails(
        input  = BLOCK_PII,
        output = BLOCK_PII,
    ),
)

# behavior=BLOCK: request is rejected with 400 if PII is detected.
# behavior=MASK:  PII is replaced with placeholder tokens before the model.
# behavior=NONE:  guardrail is off (default).
# The choice depends on policy. Mask for analytics; block for anything
# that must never see PII, even in redacted form.
