"""
Chapter 46, Listing 46.12 - Explicit tracing for custom code: decorator + context-manager patterns.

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


# Explicit tracing for custom code: decorator + context-manager patterns.
import mlflow

# The @mlflow.trace decorator wraps any function. Arguments become the
# span's inputs; the return value becomes the output.
@mlflow.trace(span_type="RETRIEVER")
def hybrid_retrieve(query: str, final_k: int = 5) -> list[dict]:
    # Inner spans nest under this one automatically.
    with mlflow.start_span(name="vector_topk", span_type="RETRIEVER") as s:
        s.set_inputs({"query": query, "k": 20})
        vector_hits = vector_topk(query, k=20)
        s.set_outputs({"n_hits": len(vector_hits)})

    with mlflow.start_span(name="bm25_topk", span_type="RETRIEVER") as s:
        s.set_inputs({"query": query, "k": 20})
        bm25_hits = bm25_topk(query, k=20)
        s.set_outputs({"n_hits": len(bm25_hits)})

    with mlflow.start_span(name="rrf_fuse") as s:
        fused = rrf_fuse([vector_hits, bm25_hits])
        s.set_outputs({"n_fused": len(fused)})

    with mlflow.start_span(name="rerank", span_type="RERANKER") as s:
        s.set_inputs({"query": query, "n_candidates": 30})
        final = rerank(query, fused[:30], top_n=final_k)
        s.set_outputs({"final_k": len(final)})

    return final

# Usage: calling hybrid_retrieve creates a trace tree automatically, even
# without turning on library autolog. Decorated functions are the cleanest
# way to instrument home-grown pipeline steps.
chunks = hybrid_retrieve("opened headphones return policy")
