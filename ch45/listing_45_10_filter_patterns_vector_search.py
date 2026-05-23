"""
Chapter 45, Listing 45.10 - Filter patterns Vector Search supports. Push these down; do not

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


# Filter patterns Vector Search supports. Push these down; do not
# filter after retrieval, or you lose the top-K guarantee.

# Equality (single value)
results = index.similarity_search(
    query_text="damaged item return",
    columns=["chunk_id", "chunk_text", "source_doc", "category"],
    num_results=5,
    filters={"source_doc": "returns_policy.md"},
)

# Set membership: match any of several values
results = index.similarity_search(
    query_text="warranty on electronics",
    columns=["chunk_id", "chunk_text", "category"],
    num_results=5,
    filters={"category": ["electronics", "accessories"]},
)

# Range comparison on numeric or date columns
results = index.similarity_search(
    query_text="recent policy changes",
    columns=["chunk_id", "chunk_text", "last_updated"],
    num_results=5,
    filters={"last_updated >=": "2026-01-01"},
)

# NOT a match: exclude superseded documents
results = index.similarity_search(
    query_text="shipping cost",
    columns=["chunk_id", "chunk_text", "status"],
    num_results=5,
    filters={"status NOT": "deprecated"},
)

# AND of multiple filters (default when you pass several keys)
results = index.similarity_search(
    query_text="electronics return rules",
    columns=["chunk_id", "chunk_text", "category", "locale"],
    num_results=5,
    filters={
        "category": "electronics",
        "locale":   "en-IN",
        "status NOT": "deprecated",
    },
)

# OR across columns: wrap conditions in a top-level "OR" list
results = index.similarity_search(
    query_text="damaged goods handling",
    columns=["chunk_id", "chunk_text", "source_doc"],
    num_results=5,
    filters={
        "OR": [
            {"source_doc": "returns_policy.md"},
            {"source_doc": "damages_sop.md"},
        ]
    },
)
