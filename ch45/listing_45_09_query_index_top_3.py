"""
Chapter 45, Listing 45.9 - Query the index. Top-3 nearest neighbors by cosine similarity.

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


# Query the index. Top-3 nearest neighbors by cosine similarity.
index = vsc.get_index(
    endpoint_name="retail-vs-endpoint",
    index_name="main_prod.retail.policy_chunks_idx",
)

results = index.similarity_search(
    query_text="How do I return damaged electronics?",
    columns=["chunk_id", "chunk_text", "source_doc"],
    num_results=3,
    filters=None,                               # optional, see below
)

# Shape of the response
for row in results["result"]["data_array"]:
    chunk_id, chunk_text, source_doc, score = row
    print(f"[{score:.3f}] {source_doc} :: {chunk_id}")
    print(f"         {chunk_text[:100]}...")

# [0.874] returns_policy.md :: chunk_4
#          Damaged electronics may be returned within 30 days of delivery...
# [0.812] returns_policy.md :: chunk_5
#          To return a damaged item, package it securely and include the RMA...
# [0.761] faq.md :: chunk_12
#          For damaged products, please contact support before shipping back...

# Metadata filters narrow the search to a subset of the index:
results = index.similarity_search(
    query_text="return policy for clothing",
    columns=["chunk_id", "chunk_text", "source_doc"],
    num_results=3,
    filters={"source_doc": "returns_policy.md"},   # only this document
)
