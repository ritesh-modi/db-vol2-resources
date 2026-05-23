"""
Chapter 46, Listing 46.2 - A complete MLflow run that trains the retail recommender.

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

# A complete MLflow run that trains the retail recommender.
import mlflow
import mlflow.xgboost
import matplotlib.pyplot as plt
import xgboost as xgb
from sklearn.metrics import ndcg_score, roc_auc_score

mlflow.set_experiment("/Shared/retail_experiments/recommender")

with mlflow.start_run(run_name="xgb_v3_2026_04_22") as run:
    # 1) LOG THE INPUT. Points at the UC table + a version snapshot.
    train_df = spark.table("main_prod.retail.user_features")
    mlflow.log_input(
        mlflow.data.from_spark(train_df,
                               table_name="main_prod.retail.user_features"),
        context="training",
    )

    # 2) LOG PARAMETERS. Everything a reader would need to reproduce.
    params = {
        "max_depth":         6,
        "learning_rate":     0.05,
        "n_estimators":      400,
        "subsample":         0.8,
        "objective":         "rank:pairwise",
        "train_fraction":    0.8,
        "random_seed":       42,
    }
    mlflow.log_params(params)

    # 3) TRAIN. Every round's metric gets logged as a step series.
    model = xgb.XGBRanker(**params, eval_metric="ndcg@10")
    model.fit(X_train, y_train, group=group_train,
              eval_set=[(X_val, y_val)], eval_group=[group_val],
              verbose=False)

    # Log the per-round learning curve as a metric time series.
    for step, score in enumerate(model.evals_result()["validation_0"]["ndcg@10"]):
        mlflow.log_metric("val_ndcg_at_10", score, step=step)

    # 4) FINAL METRICS. Headline numbers the registry and promotion use.
    preds_val = model.predict(X_val)
    final_metrics = {
        "ndcg_at_10":    float(ndcg_score([y_val], [preds_val])),
        "val_auc":       float(roc_auc_score(y_val > 0, preds_val)),
        "n_train_rows":  int(len(X_train)),
        "n_val_rows":    int(len(X_val)),
    }
    mlflow.log_metrics(final_metrics)

    # 5) ARTIFACTS: feature importance plot, confusion-like ranking summary.
    fig, ax = plt.subplots(figsize=(6, 4))
    xgb.plot_importance(model, ax=ax, max_num_features=20)
    mlflow.log_figure(fig, "feature_importance.png")
    plt.close(fig)

    # 6) MODEL. Use the flavor-specific logger. This is what the registry
    #    later promotes; UC naming hooks in here.
    mlflow.xgboost.log_model(
        xgb_model=model,
        artifact_path="model",
        registered_model_name="main_prod.retail.recommender_model",
        signature=mlflow.models.infer_signature(X_val, preds_val),
        input_example=X_val.iloc[:3],
    )

    # 7) TAGS. Any freeform metadata downstream jobs might want to filter by.
    mlflow.set_tag("owner",      "retail-mlops")
    mlflow.set_tag("algorithm",  "xgboost_ranker")
    mlflow.set_tag("data_date",  "2026-04-22")
    mlflow.set_tag("purpose",    "weekly_training")

    print(f"Run {run.info.run_id} finished. Registered new model version.")
