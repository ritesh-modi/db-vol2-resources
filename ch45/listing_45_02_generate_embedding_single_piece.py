"""
Chapter 45, Listing 45.2 - Generate an embedding for a single piece of text.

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


# Generate an embedding for a single piece of text.
# The response shape is a list of floats; the length is the embedding
# dimension, which is fixed per model (commonly 768, 1024, or 1536).

from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

resp = w.serving_endpoints.query(
    name="databricks-gte-large-en",          # the built-in embedding model
    input=["What is the return policy on electronics?"],
)

# The response is the same shape OpenAI uses: one 'data' entry per input.
vector = resp.data[0]["embedding"]
print(len(vector))                                  # 1024 floats
print(vector[:5])
# [0.0123, 0.0874, 0.0031, -0.0044, 0.0216]
print(resp.usage)
# {"prompt_tokens": 9, "total_tokens": 9}           # input-only; no output tokens

# Batch: send multiple strings in one call; the response order matches input order.
# Batching is the single biggest performance improvement on embedding workloads.
texts = [
    "Return policy for electronics",
    "How do I send something back",
    "The weather in Bangalore is pleasant in autumn",   # unrelated, for contrast
]
resp = w.serving_endpoints.query(
    name="databricks-gte-large-en",
    input=texts,
)
vectors = [d["embedding"] for d in resp.data]
