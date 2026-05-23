"""
Chapter 46, Listing 46.3 - Autologging for sklearn/xgboost/lightgbm/tensorflow/pytorch/pytorch-lightning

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


# Autologging for sklearn/xgboost/lightgbm/tensorflow/pytorch/pytorch-lightning
# and many others. One call; everything below gets captured automatically.
import mlflow
mlflow.autolog()

# Or, per-framework:
mlflow.xgboost.autolog(log_input_examples=True, log_model_signatures=True)

# Then train as usual. Every fit/score call logs the params, per-epoch
# metrics, model artifact, and input signature without any explicit
# log_* calls. You still open the run yourself if you want custom tags or
# additional metrics.

with mlflow.start_run(run_name="autolog_v1"):
    model = xgb.XGBRanker(max_depth=6, learning_rate=0.05, n_estimators=400)
    model.fit(X_train, y_train, group=group_train,
              eval_set=[(X_val, y_val)], eval_group=[group_val])
    # That's it. Params, metrics, model are all logged.
