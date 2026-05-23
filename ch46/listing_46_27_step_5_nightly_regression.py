"""
Chapter 46, Listing 46.27 - Step 5: nightly regression check. Runs the full eval suite against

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

# Step 5: nightly regression check. Runs the full eval suite against
# the current @prod version and alerts on drop.

def nightly_regression_check():
    current = client.get_model_version_by_alias(UC_NAME, "prod")
    with mlflow.start_run(run_name=f"nightly_{date.today()}") as run:
        result = mlflow.evaluate(
            model=f"models:/{UC_NAME}/{current.version}",
            data=spark.table("main_prod.retail.recommender_eval").toPandas(),
            targets="clicked",
            model_type="classifier",
        )

        # Compare to the last 7 nightly runs' average.
        prior = mlflow.search_runs(
            experiment_names=["/Shared/retail_experiments/recommender"],
            filter_string="tags.mlflow.runName LIKE 'nightly_%'",
            order_by=["start_time DESC"],
            max_results=7,
        )
        prior_avg = prior["metrics.ndcg_at_10"].mean() if len(prior) else 1.0

        current_ndcg = result.metrics["ndcg_at_10"]
        if prior_avg and (prior_avg - current_ndcg) > 0.03:
            raise RuntimeError(
                f"Regression: NDCG dropped from {prior_avg:.3f} to {current_ndcg:.3f}"
            )

nightly_regression_check()
