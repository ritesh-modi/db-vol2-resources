# Chapter 50 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 50.1 | `listing_50_01_data_parallel_pytorch_training.py` | python | A data-parallel PyTorch training function. This is what |
| 50.2 | `listing_50_02_launch_training_function_across.py` | python | Launch the training function across the cluster. One call. |
| 50.3 | `listing_50_03_deepspeed_configured_training_function.py` | python | DeepSpeed-configured training function. The DeepSpeed Distributor |
| 50.4 | `listing_50_04_launch_deepspeed_distributor_interface.py` | python | Launch with DeepSpeed Distributor. Interface mirrors TorchDistributor. |
| 50.5 | `listing_50_05_starting_ray_databricks_cluster.py` | python | Starting Ray on a Databricks cluster. |
| 50.6 | `listing_50_06_ray_tune_hyperparameter_sweep.py` | python | A Ray Tune hyperparameter sweep on the retail classifier. |
| 50.7 | `listing_50_07_serverless_gpu_training_run.py` | python | A serverless GPU training run from a notebook. |
| 50.8 | `listing_50_08_complete_checkpoint_save_resume.py` | python | A complete checkpoint save and resume. Every piece of state the |
| 50.9 | `listing_50_09_production_checkpoint_rotation_keep.py` | python | The production checkpoint rotation. Keep the last three checkpoints |
| 50.10 | `listing_50_10_pre_launch_budget_calculator.py` | python | The pre-launch budget calculator. Run it in a notebook before you |
| 50.11 | `listing_50_11_memory_estimation_run_before.py` | python | Memory estimation. Run before launching any new configuration. |
| 50.12 | `listing_50_12_rank_0_gated_mlflow.py` | python | Rank-0-gated MLflow logging inside the distributed training function. |
| 50.13 | `listing_50_13_fine_tune_sentiment.py` | python | fine_tune_sentiment |
| 50.14 | `listing_50_14_job_runs_training_script.yml` | yaml | The job that runs the training script. Defined in a bundle; managed |
| 50.15 | `listing_50_15_deploy_fine_tuned_model.py` | python | Deploy the fine-tuned model behind a Model Serving endpoint. |

`_runtime.py` provides local fallbacks for `spark` and `dlt` so Python
listings import cleanly outside Databricks.
