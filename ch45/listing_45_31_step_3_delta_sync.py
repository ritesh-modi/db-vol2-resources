"""
Chapter 45, Listing 45.31 - Step 3: delta-sync index on the chunks table. CONTINUOUS pipeline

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


# Step 3: delta-sync index on the chunks table. CONTINUOUS pipeline
# so policy updates land without manual sync calls.

from databricks.vector_search.client import VectorSearchClient
vsc = VectorSearchClient()

# One-time: make sure the endpoint exists.
try:
    vsc.get_endpoint("retail-vs-endpoint")
except Exception:
    vsc.create_endpoint(name="retail-vs-endpoint", endpoint_type="STANDARD")

# Delta-sync index. CONTINUOUS keeps itself current; TRIGGERED would
# need a scheduled job.
vsc.create_delta_sync_index(
    endpoint_name="retail-vs-endpoint",
    index_name="main_prod.retail.rag_chunks_idx",
    source_table_name="main_prod.retail.rag_chunks",
    pipeline_type="CONTINUOUS",
    primary_key="chunk_id",
    embedding_source_column="chunk_text",
    embedding_model_endpoint_name="databricks-gte-large-en",
)

vsc.get_index("retail-vs-endpoint",
              "main_prod.retail.rag_chunks_idx").wait_until_ready()
