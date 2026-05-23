# Chapter 46 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 46.1 | `listing_46_01_set_experiment_once_project.py` | python | Set up an experiment once per project. Subsequent runs attach to it. |
| 46.2 | `listing_46_02_complete_mlflow_run_trains.py` | python | A complete MLflow run that trains the retail recommender. |
| 46.3 | `listing_46_03_autologging_sklearn_xgboost_lightgbm.py` | python | Autologging for sklearn/xgboost/lightgbm/tensorflow/pytorch/pytorch-lightning |
| 46.4 | `listing_46_04_find_best_run_given.py` | python | Find the best run for a given experiment, by any metric. |
| 46.5 | `listing_46_05_registered_model_uc_object.sql` | sql | A registered model is a UC object. GRANTs work the same as on tables. |
| 46.6 | `listing_46_06_register_run_s_model.py` | python | Register a run's model to the UC registry. Creates a new version. |
| 46.7 | `listing_46_07_list_every_version_registered.py` | python | List every version of a registered model, sorted newest first. |
| 46.8 | `listing_46_08_set_move_query_aliases.py` | python | Set, move, and query aliases on a registered model. |
| 46.9 | `listing_46_09_every_caller_loads_alias.py` | python | Every caller loads by alias. No version numbers in application code. |
| 46.10 | `listing_46_10_set_search_tags_model.py` | python | Set and search tags on model versions. |
| 46.11 | `listing_46_11_automatic_tracing_supported_genai.py` | python | Automatic tracing for supported GenAI libraries. |
| 46.12 | `listing_46_12_explicit_tracing_custom_code.py` | python | Explicit tracing for custom code: decorator + context-manager patterns. |
| 46.13 | `listing_46_13_trace_rows_land_managed.sql` | sql | Trace rows land in a managed UC Delta table. The schema is fixed: |
| 46.14 | `listing_46_14_mlflow_evaluation_classification_regress.py` | python | MLflow Evaluation for a classification / regression model. |
| 46.15 | `listing_46_15_llm_judge_eval_mlflow.py` | python | LLM-as-judge eval via mlflow.evaluate for a RAG pipeline. |
| 46.16 | `listing_46_16_promotion_job_evaluate_gate.py` | python | Promotion job: evaluate, gate, promote. |
| 46.17 | `listing_46_17_deploy_update_query_delete.py` | python | Deploy, update, query, delete via MLflow Deployments. |
| 46.18 | `listing_46_18_log_hugging_face_pipeline.py` | python | Log a Hugging Face pipeline as a transformers flavor. |
| 46.19 | `listing_46_19_custom_pyfunc_blends_pre.py` | python | A custom pyfunc that blends a pre-processor, a classifier, and a |
| 46.20 | `listing_46_20_rollback_bad_promotion_line.py` | python | Rollback a bad promotion. One line. Seconds to propagate. |
| 46.21 | `listing_46_21_last_20_alias_moves.sql` | sql | The last 20 alias moves on any registry model in the prod catalog. |
| 46.22 | `listing_46_22_given_trace_id_bad.py` | python | Given a trace_id from a bad production call, trace back to the run. |
| 46.23 | `listing_46_23_step_1_weekly_training.py` | python | Step 1: the weekly training job. Runs every Sunday at 02:00; writes a |
| 46.24 | `listing_46_24_step_2_evaluate_newly.py` | python | Step 2: evaluate the newly-registered version. Runs immediately after |
| 46.25 | `listing_46_25_step_3_gated_promotion.py` | python | Step 3: a gated promotion. Runs after manual or automated approval. |
| 46.26 | `listing_46_26_step_4_serving_endpoint.py` | python | Step 4: the serving endpoint. Created once; pointed at @prod so |
| 46.27 | `listing_46_27_step_5_nightly_regression.py` | python | Step 5: nightly regression check. Runs the full eval suite against |

`_runtime.py` provides local fallbacks for `spark` and `dlt` so Python
listings import cleanly outside Databricks.
