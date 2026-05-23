"""
Chapter 45, Listing 45.25 - Compute recall@k and MRR over the full eval set.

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

# Compute recall@k and MRR over the full eval set.
import pandas as pd

def recall_at_k(retrieved: list[str], relevant: set[str], k: int) -> float:
    top_k = retrieved[:k]
    return 1.0 if any(r in relevant for r in top_k) else 0.0

def reciprocal_rank(retrieved: list[str], relevant: set[str]) -> float:
    for rank, r in enumerate(retrieved, start=1):
        if r in relevant:
            return 1.0 / rank
    return 0.0

def evaluate_retrieval(eval_table: str, retriever, k_values=(1, 3, 5, 10)) -> dict:
    eval_df = spark.table(eval_table).toPandas()
    # Skip the refusal rows; they have no ground truth chunks to retrieve.
    eval_df = eval_df[~eval_df["must_refuse"]]

    per_question = []
    for _, row in eval_df.iterrows():
        # retriever returns a list of chunk_ids, ranked.
        retrieved = [c["chunk_id"] for c in retriever(row["question"])]
        relevant  = set(row["supporting_chunks"])
        rr = reciprocal_rank(retrieved, relevant)
        rec = {f"recall@{k}": recall_at_k(retrieved, relevant, k)
               for k in k_values}
        per_question.append({"question_id": row["question_id"],
                             "reciprocal_rank": rr,
                             **rec})

    per_q_df = pd.DataFrame(per_question)
    # Mean across the eval set = the headline numbers.
    return {
        "mrr": per_q_df["reciprocal_rank"].mean(),
        **{f"recall@{k}": per_q_df[f"recall@{k}"].mean()
           for k in k_values},
        "n_questions": len(per_q_df),
        "per_question": per_q_df,      # for drill-down and slicing
    }

# Run against the hybrid retriever from Section 45.5.
scores = evaluate_retrieval(
    eval_table="main_prod.retail_eval.rag_eval_set",
    retriever=lambda q: hybrid_retrieve(q, final_k=10),
)
print(f"MRR:       {scores['mrr']:.3f}")
for k in (1, 3, 5, 10):
    print(f"recall@{k}: {scores[f'recall@{k}']:.3f}")
