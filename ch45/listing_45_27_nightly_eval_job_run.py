"""
Chapter 45, Listing 45.27 - Nightly eval job: run the suite, write to a versioned table,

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

# Nightly eval job: run the suite, write to a versioned table,
# fail loudly on regression.
from datetime import datetime
from pyspark.sql import functions as F

def nightly_eval() -> None:
    retrieval_scores = evaluate_retrieval(
        "main_prod.retail_eval.rag_eval_set",
        retriever=lambda q: hybrid_retrieve(q, final_k=10),
    )
    answer_scores = evaluate_answers("main_prod.retail_eval.rag_eval_set")

    # Write results to a versioned table; every run is a new row.
    run_row = spark.createDataFrame([{
        "run_id":        datetime.utcnow().isoformat(),
        "mrr":           float(retrieval_scores["mrr"]),
        "recall_at_5":   float(retrieval_scores["recall@5"]),
        "recall_at_10":  float(retrieval_scores["recall@10"]),
        "faithfulness":  float(answer_scores["faithfulness"].mean()),
        "relevance":     float(answer_scores["relevance"].mean()),
        "n_questions":   retrieval_scores["n_questions"],
    }])
    run_row.write.mode("append").saveAsTable("main_prod.retail_eval.rag_eval_runs")

    # Regression check: compare to the last 7 runs' average.
    prev = spark.table("main_prod.retail_eval.rag_eval_runs") \
        .orderBy(F.desc("run_id")).limit(7).agg(F.avg("mrr")).collect()[0][0]

    current = retrieval_scores["mrr"]
    if prev and (prev - current) > 0.03:
        raise RuntimeError(
            f"RAG regression: MRR dropped from {prev:.3f} to {current:.3f}")

    print(f"Eval OK. MRR={current:.3f}, faithfulness="
          f"{answer_scores['faithfulness'].mean():.3f}")

# Schedule this as a Lakeflow job with a daily trigger. Alerts on failure
# go to the same on-call rotation that owns the storefront chatbot.
