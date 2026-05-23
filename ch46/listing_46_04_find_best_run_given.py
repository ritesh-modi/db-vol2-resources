"""
Chapter 46, Listing 46.4 - Find the best run for a given experiment, by any metric.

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


# Find the best run for a given experiment, by any metric.
import mlflow

runs = mlflow.search_runs(
    experiment_names=["/Shared/retail_experiments/recommender"],
    filter_string="tags.algorithm = 'xgboost_ranker' and status = 'FINISHED'",
    order_by=["metrics.ndcg_at_10 DESC"],
    max_results=5,
)
print(runs[["run_id", "metrics.ndcg_at_10", "params.max_depth", "tags.data_date"]])

# Compare two runs head-to-head (e.g., last week vs this week).
def diff_runs(run_a_id: str, run_b_id: str):
    a = mlflow.get_run(run_a_id)
    b = mlflow.get_run(run_b_id)
    metrics = sorted(set(a.data.metrics) | set(b.data.metrics))
    print(f"{'metric':40}  A: {run_a_id[:8]}  B: {run_b_id[:8]}")
    for m in metrics:
        va = a.data.metrics.get(m, float('nan'))
        vb = b.data.metrics.get(m, float('nan'))
        print(f"{m:40}  {va:10.4f}   {vb:10.4f}")
