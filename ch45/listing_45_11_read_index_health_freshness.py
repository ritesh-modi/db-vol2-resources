"""
Chapter 45, Listing 45.11 - Read the index health, freshness, and row count.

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


# Read the index health, freshness, and row count.
from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()
index = vsc.get_index(
    endpoint_name="retail-vs-endpoint",
    index_name="main_prod.retail.policy_chunks_idx",
)

status = index.describe()
# status is a dict; the useful fields:
print(status["status"]["ready"])                 # True when serving queries
print(status["status"]["index_url"])             # Cluster URL for debug
print(status["status"]["indexed_row_count"])     # rows currently indexed
print(status["status"]["pending_row_count"])     # rows waiting to index
print(status["status"]["message"])               # human-readable detail

# A simple health check you can call from a job:
def index_is_healthy(index, max_pending_rows: int = 1000) -> bool:
    st = index.describe()["status"]
    if not st["ready"]:
        return False
    if st.get("pending_row_count", 0) > max_pending_rows:
        return False
    return True

# Manually trigger a sync (TRIGGERED pipelines only)
index.sync()

# The same check as a scheduled Lakeflow job: if the pending queue grows,
# page the on-call engineer. Silent staleness is the most common RAG bug.
