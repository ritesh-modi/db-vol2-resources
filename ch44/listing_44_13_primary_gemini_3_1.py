"""
Chapter 44, Listing 44.13 - Primary endpoint with Databricks AI Gateway fallback enabled.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: as of 2026 the Databricks AI Gateway fallback is a single
on/off toggle (`FallbackConfig(enabled=True)`). You do NOT specify a
fallback target, nor a list of trigger conditions — Databricks selects
the fallback automatically (any other endpoint serving the same logical
model, on 5xx / timeout / 429). Fallback is supported on Provisioned
Throughput and External Model endpoints; pay-per-token Foundation Model
endpoints return `Fallback is not currently supported for this endpoint
type in this workspace.`
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Enable AI Gateway fallback on a primary endpoint. The gateway
# fails over automatically on 5xx, timeout, or 429. The fallback
# target is chosen by Databricks; the caller does not specify it.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import FallbackConfig

w = WorkspaceClient()

w.serving_endpoints.put_ai_gateway(
    name="retail-summarizer",                  # primary endpoint
    fallback_config=FallbackConfig(enabled=True),
)

# The caller never changes. It still POSTs to
# /serving-endpoints/retail-summarizer/invocations. The gateway handles
# the primary-first, fallback-on-failure dance silently.
