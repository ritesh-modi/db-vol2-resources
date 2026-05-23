"""
Chapter 45, Listing 45.21 - Refusal-aware RAG: short-circuit when retrieval is weak, log the query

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

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# Refusal-aware RAG: short-circuit when retrieval is weak, log the query
# for the quarterly eval-set refresh.

RELEVANCE_THRESHOLD = 0.50   # on BGE; calibrate on your eval set

def rag_answer_with_guardrails(question: str) -> dict:
    chunks = hybrid_retrieve(question, final_k=5)

    # Weak retrieval: refuse early, do not waste a generation call.
    top_score = chunks[0]["rerank_score"] if chunks else 0.0
    if top_score < RELEVANCE_THRESHOLD:
        log_unanswered(question, top_score)       # for eval-set refresh
        return {
            "answer":    "The provided documents do not answer that question.",
            "citations": [],
            "chunks":    chunks,
            "refusal_reason": "low_retrieval_score",
        }

    # Normal path: build prompt, call the model.
    result = rag_answer(question)

    # Model-driven refusal: trust the model's own words.
    if result["answer"].startswith("The provided documents do not"):
        log_unanswered(question, top_score)
        result["refusal_reason"] = "model_refused"

    return result

def log_unanswered(question: str, top_score: float):
    # Write to a UC table the MLOps team reviews weekly.
    spark.createDataFrame([(question, top_score,
                            current_timestamp())],
                          "question STRING, top_score DOUBLE, ts TIMESTAMP") \
         .write.mode("append").saveAsTable("main_prod.retail.rag_unanswered")
