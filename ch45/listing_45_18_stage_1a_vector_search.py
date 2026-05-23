"""
Chapter 45, Listing 45.18 - Stage 1a: vector search. Already covered in Section 45.3.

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

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# Stage 1a: vector search. Already covered in Section 45.3.
from databricks.vector_search.client import VectorSearchClient

vsc = VectorSearchClient()
index = vsc.get_index(
    endpoint_name="retail-vs-endpoint",
    index_name="main_prod.retail.policy_chunks_idx",
)

def vector_topk(query: str, k: int = 20) -> list[dict]:
    r = index.similarity_search(
        query_text=query,
        columns=["chunk_id", "chunk_text", "source_doc"],
        num_results=k,
    )
    return [
        {"chunk_id": row[0], "chunk_text": row[1],
         "source_doc": row[2], "score": row[3]}
        for row in r["result"]["data_array"]
    ]

# Stage 1b: BM25. Databricks SQL includes full-text search via the
# `text_contains` and `bm25_score` functions on text columns with a
# text index. An SQL-side call returns rows ranked by BM25.

def bm25_topk(query: str, k: int = 20) -> list[dict]:
    tokens = query.lower().split()
    # Build a MATCH query against the chunk table (DBSQL full-text search).
    rows = spark.sql(f'''
        SELECT chunk_id, chunk_text, source_doc,
               bm25_score(chunk_text, "{query}") AS score
        FROM main_prod.retail.policy_chunks
        WHERE text_contains(chunk_text, "{query}")
        ORDER BY score DESC
        LIMIT {k}
    ''').collect()
    return [dict(r.asDict()) for r in rows]

# Stage 2: Reciprocal Rank Fusion.
def rrf_fuse(lists: list[list[dict]], k: int = 60) -> list[dict]:
    '''Each list is a ranked list of candidates. k is the RRF constant.'''
    scores: dict[str, float] = {}
    cache: dict[str, dict]   = {}
    for result_list in lists:
        for rank, hit in enumerate(result_list, start=1):
            cid = hit["chunk_id"]
            scores[cid] = scores.get(cid, 0.0) + 1.0 / (k + rank)
            cache[cid] = hit
    fused = sorted(cache.values(),
                   key=lambda r: scores[r["chunk_id"]], reverse=True)
    for r in fused:
        r["rrf_score"] = scores[r["chunk_id"]]
    return fused

# Stage 3: rerank with a cross-encoder. A dedicated Model Serving
# endpoint for rerankers ships as part of the Foundation Model catalogue.
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

def rerank(query: str, candidates: list[dict], top_n: int = 5) -> list[dict]:
    resp = w.serving_endpoints.query(
        name="databricks-rerank-v1",
        input={
            "query": query,
            "documents": [c["chunk_text"] for c in candidates],
            "top_n": top_n,
        },
    )
    reranked = []
    for r in resp.data:
        cand = candidates[r["index"]]
        cand["rerank_score"] = r["relevance_score"]
        reranked.append(cand)
    return reranked

# Put the three stages together.
def hybrid_retrieve(query: str, final_k: int = 5) -> list[dict]:
    v = vector_topk(query, k=20)
    b = bm25_topk(query, k=20)
    fused = rrf_fuse([v, b])
    return rerank(query, fused[:30], top_n=final_k)

# Try it.
results = hybrid_retrieve("return policy for damaged electronics", final_k=5)
for r in results:
    print(f"{r['rerank_score']:.3f}  {r['source_doc']}  :: {r['chunk_id']}")
