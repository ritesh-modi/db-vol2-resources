"""
Chapter 45, Listing 45.7 - Create the Vector Search endpoint. One-time setup; existing ones are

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


# Create the Vector Search endpoint. One-time setup; existing ones are
# reused across indexes.
from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()

ENDPOINT_NAME = "retail-vs-endpoint"

# Idempotent: safe to run repeatedly; creates the endpoint if missing.
try:
    vsc.get_endpoint(ENDPOINT_NAME)
    print(f"Endpoint {ENDPOINT_NAME} already exists.")
except Exception:
    vsc.create_endpoint(
        name=ENDPOINT_NAME,
        endpoint_type="STANDARD",          # STANDARD or STORAGE_OPTIMIZED
    )
    print(f"Created endpoint {ENDPOINT_NAME}.")
