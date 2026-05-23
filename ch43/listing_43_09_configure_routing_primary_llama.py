"""
Chapter 43, Listing 43.9 - Configure routing: primary to Llama, fall back to Claude on failure.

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


# Configure routing: enable fallback on the gateway.
#
# Real SDK shape (databricks-sdk 0.110.0): `put_ai_gateway` accepts a
# `fallback_config=FallbackConfig(enabled=...)` kwarg. `AiGatewayRoutingConfig`
# and `AiGatewayFallbackConfig` do not exist in the SDK; neither do the
# `fallback_target` and `trigger_on` parameters the chapter showed. Fallback
# is a per-endpoint on/off flag — Databricks picks the fallback model and
# retry triggers internally. To route between specific named models, build
# a multi-served-entity endpoint with traffic_config weights instead.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import FallbackConfig

w = WorkspaceClient()

w.serving_endpoints.put_ai_gateway(
    name="retail-assistant",
    fallback_config=FallbackConfig(enabled=True),
)

# When fallback is enabled, the gateway routes around rate limits and
# transient errors automatically. The retry path is not user-configurable
# in this SDK version; for explicit primary/secondary routing across
# named external models, define multiple `served_entities` with an
# `external_model` block each and assign weights via `traffic_config`.
