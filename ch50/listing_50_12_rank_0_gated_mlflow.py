"""
Chapter 50, Listing 50.12 - Rank-0-gated MLflow logging inside the distributed training function.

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


# Rank-0-gated MLflow logging inside the distributed training function.
import mlflow, torch
import os

def maybe_log(step: int, metrics: dict):
    '''Only rank 0 logs; others no-op.'''
    if int(os.environ.get("RANK", 0)) != 0:
        return
    mlflow.log_metrics(metrics, step=step)

def training_loop(model, optimizer, loader):
    if int(os.environ.get("RANK", 0)) == 0:
        mlflow.start_run(run_name="fine_tune_dist")
        mlflow.log_params({
            "world_size": os.environ["WORLD_SIZE"],
            "gpu_type":   torch.cuda.get_device_name(0),
            "batch_size": loader.batch_size,
        })

    step = 0
    for batch in loader:
        loss = model(**batch).loss
        loss.backward()
        # Gradient norm is the underrated metric. Watch for sudden climbs.
        grad_norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        optimizer.zero_grad()

        if step % 50 == 0:
            maybe_log(step, {
                "loss":            float(loss),
                "grad_norm":       float(grad_norm),
                "lr":              float(optimizer.param_groups[0]["lr"]),
                "gpu_mem_alloc":   torch.cuda.memory_allocated() / 1e9,
                "gpu_mem_reserved": torch.cuda.memory_reserved() / 1e9,
            })
        step += 1
