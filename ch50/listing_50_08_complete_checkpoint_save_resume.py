"""
Chapter 50, Listing 50.8 - A complete checkpoint save and resume. Every piece of state the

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


# A complete checkpoint save and resume. Every piece of state the
# training loop depends on goes into the checkpoint.

import torch, random, numpy as np, os

def save_checkpoint(model, optimizer, scheduler, epoch, step, path):
    if int(os.environ.get("RANK", 0)) != 0:
        return                             # only rank 0 writes the checkpoint
    torch.save({
        "epoch":           epoch,
        "step":            step,
        "model_state":     model.module.state_dict() if hasattr(model, "module")
                           else model.state_dict(),
        "optimizer_state": optimizer.state_dict(),
        "scheduler_state": scheduler.state_dict(),
        "torch_rng":       torch.get_rng_state(),
        "cuda_rng":        torch.cuda.get_rng_state_all(),
        "numpy_rng":       np.random.get_state(),
        "python_rng":      random.getstate(),
    }, path)

def load_checkpoint(model, optimizer, scheduler, path) -> tuple:
    '''Returns the epoch and step to resume from.'''
    if not os.path.exists(path):
        return 0, 0                         # no checkpoint yet; fresh start
    ck = torch.load(path, map_location="cpu")
    target = model.module if hasattr(model, "module") else model
    target.load_state_dict(ck["model_state"])
    optimizer.load_state_dict(ck["optimizer_state"])
    scheduler.load_state_dict(ck["scheduler_state"])
    torch.set_rng_state(ck["torch_rng"])
    torch.cuda.set_rng_state_all(ck["cuda_rng"])
    np.random.set_state(ck["numpy_rng"])
    random.setstate(ck["python_rng"])
    return ck["epoch"], ck["step"]
