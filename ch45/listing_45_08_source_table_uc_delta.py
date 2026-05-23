"""
Chapter 45, Listing 45.8 - The source table: a UC Delta table of chunked policy text.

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


# The source table: a UC Delta table of chunked policy text.
# Columns: chunk_id (string), chunk_text (string), source_doc (string),
#          last_updated (timestamp). Change-data feed is ENABLED.

# Run once in SQL to prepare the source table:
#   CREATE TABLE main_prod.retail.policy_chunks (
#       chunk_id     STRING,
#       chunk_text   STRING,
#       source_doc   STRING,
#       last_updated TIMESTAMP
#   )
#   TBLPROPERTIES (
#       delta.enableChangeDataFeed = true
#   );

# Create the delta-sync index. One call; Vector Search owns the rest.
from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()
INDEX = "main_prod.retail.policy_chunks_idx"

vsc.create_delta_sync_index(
    endpoint_name="retail-vs-endpoint",
    index_name=INDEX,
    source_table_name="main_prod.retail.policy_chunks",
    pipeline_type="TRIGGERED",                  # TRIGGERED or CONTINUOUS
    primary_key="chunk_id",
    embedding_source_column="chunk_text",
    embedding_model_endpoint_name="databricks-gte-large-en",
)

# Wait for the initial sync to complete. First sync can take minutes on a
# large corpus; subsequent syncs only touch changed rows.
index = vsc.get_index(endpoint_name="retail-vs-endpoint", index_name=INDEX)
index.wait_until_ready(verbose=True)
print(f"Index {INDEX} is READY.")
