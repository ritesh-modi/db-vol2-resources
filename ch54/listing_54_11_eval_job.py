"""
Chapter 54, Listing 54.11 - Nightly champion vs challenger evaluation.

Runs as a scheduled Lakeflow Jobs task. Loads a curated eval set, scores
both aliases of the model (prod / champion and challenger), logs all
three metrics (champion accuracy, challenger accuracy, and the gap) to
an MLflow run. A downstream Databricks SQL Alert reads the latest run
and pages if champion accuracy drops more than two points below its
seven-day rolling average (see Section 54.10).

The chapter uses the `datetime` module and the injected Spark session.
Both are made explicit here.

TIER A: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk
"""

from datetime import datetime

import mlflow
from mlflow.models import evaluate

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Nightly evaluation: compare champion vs challenger on a curated set.
with mlflow.start_run(run_name=f"eval_{datetime.now():%Y%m%d}"):
    eval_df = spark.table("retail.ml.eval_set_curated").toPandas()

    # Champion: served as 'rec_model@prod'
    champion = mlflow.pyfunc.load_model("models:/retail.ml.rec_model@prod")
    r_champ = evaluate(
        model=champion,
        data=eval_df,
        targets="clicked",
        model_type="classifier",
        evaluators=["default"],
    )

    # Challenger: served as 'rec_model@challenger'
    challenger = mlflow.pyfunc.load_model(
        "models:/retail.ml.rec_model@challenger"
    )
    r_chal = evaluate(
        model=challenger,
        data=eval_df,
        targets="clicked",
        model_type="classifier",
        evaluators=["default"],
    )

    mlflow.log_metrics({
        "champion_accuracy":   r_champ.metrics["accuracy_score"],
        "challenger_accuracy": r_chal.metrics["accuracy_score"],
        "accuracy_gap":        r_chal.metrics["accuracy_score"]
                               - r_champ.metrics["accuracy_score"],
    })
