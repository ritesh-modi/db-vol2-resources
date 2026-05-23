"""
Chapter 50, Listing 50.7 - A serverless GPU training job.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: serverless GPU compute on Databricks is exposed through the
**`gen_ai_compute_task`** field on `jobs.Task`, NOT a fictional
`serverless_gpu_compute=ServerlessGpuComputeSpec(...)` kwarg. The real
task type is `GenAiComputeTask`, which takes a `ComputeConfig` with
`num_gpus` and `gpu_type` plus a training-script path (not a notebook
path — notebooks run on the platform's notebook-task type, not on the
GenAI GPU task type). Verified by `inspect.signature` and the SDK
dataclass definitions.

NOTE on availability: GenAI compute jobs depend on workspace
entitlement; on workspaces without serverless GPU enabled the create
call returns a 400 indicating the resource is unavailable.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# A serverless GPU training run from a notebook.
# The script runs on a single-GPU instance; no cluster to provision.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.jobs import (
    Task, GenAiComputeTask, ComputeConfig, Source,
)

w = WorkspaceClient()

job = w.jobs.create(
    name="retail-sentiment-fine-tune",
    tasks=[
        Task(
            task_key="fine_tune",
            gen_ai_compute_task=GenAiComputeTask(
                dl_runtime_image="databricksruntime/gpu-llama-3:latest",
                training_script_path="/Repos/retail/fine_tune_sentiment.py",
                source=Source.WORKSPACE,
                mlflow_experiment_name="/Shared/retail/sentiment_llm",
                compute=ComputeConfig(num_gpus=1, gpu_type="H100"),
                yaml_parameters=(
                    "base_model: meta-llama/Llama-3.2-3B\n"
                    "train_dataset: main_prod.retail.review_corpus\n"
                    "output_model: main_prod.retail.sentiment_llm\n"
                    "epochs: 3\n"
                ),
            ),
        ),
    ],
)

run = w.jobs.run_now(job_id=job.job_id)
