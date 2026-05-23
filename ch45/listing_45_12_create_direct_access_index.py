"""
Chapter 45, Listing 45.12 - Create a direct-access index, then upsert and delete rows by hand.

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


# Create a direct-access index, then upsert and delete rows by hand.
from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()
DA_INDEX = "main_prod.retail.curated_faq_idx"

vsc.create_direct_access_index(
    endpoint_name="retail-vs-endpoint",
    index_name=DA_INDEX,
    primary_key="faq_id",
    embedding_dimension=1024,
    embedding_vector_column="embedding",
    schema={
        "faq_id":     "string",
        "question":   "string",
        "answer":     "string",
        "category":   "string",
        "embedding":  "array<float>",
    },
)
index = vsc.get_index(endpoint_name="retail-vs-endpoint", index_name=DA_INDEX)
index.wait_until_ready()

# Upsert: compute the embedding yourself, attach it to the row.
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

rows = [
    {"faq_id": "faq_001",
     "question": "How long does delivery take in India?",
     "answer":   "Standard delivery is 3 to 5 business days.",
     "category": "shipping"},
    {"faq_id": "faq_002",
     "question": "Can I change my delivery address after ordering?",
     "answer":   "Address changes are allowed up to 2 hours after placing the order.",
     "category": "shipping"},
]

# Embed each question (the searchable surface).
vec_resp = w.serving_endpoints.query(
    name="databricks-gte-large-en",
    input=[r["question"] for r in rows],
)
for row, emb in zip(rows, vec_resp.data):
    row["embedding"] = emb["embedding"]

index.upsert(rows)

# Delete a row by primary key
index.delete(primary_keys=["faq_001"])
