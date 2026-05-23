"""
Chapter 48, Listing 48.16 - A training-window sensitivity analysis. Run once per quarter.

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

# A training-window sensitivity analysis. Run once per quarter.
# Train the same architecture on three different windows; pick the best.

import mlflow
from datetime import date, timedelta

windows = {
    "30d":  30,
    "90d":  90,
    "180d": 180,
    "365d": 365,
}

results = {}
for label, days in windows.items():
    cutoff = date.today() - timedelta(days=days)
    train_df = spark.sql(f'''
        SELECT *
        FROM main_prod.retail.recommender_labels
        WHERE prediction_ts >= '{cutoff}'
    ''').toPandas()

    with mlflow.start_run(run_name=f"window_sensitivity_{label}"):
        mlflow.log_param("window_days", days)
        mlflow.log_metric("n_rows",     len(train_df))
        model = train_xgb(train_df)                  # same arch each time
        val_auc = evaluate(model, held_out_val)
        mlflow.log_metric("val_auc", val_auc)
        results[label] = val_auc

# Pick the window with the best val_auc; set it as the production retrain
# window for the next quarter. Re-run this analysis every three months.
best = max(results, key=results.get)
print(f"Best training window: {best} (val_auc={results[best]:.4f})")
