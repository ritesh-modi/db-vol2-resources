"""
Chapter 50, Listing 50.3 - DeepSpeed-configured training function. The DeepSpeed Distributor
launches it across the cluster the same way TorchDistributor would.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: requires a GPU-enabled classic-compute cluster with DeepSpeed
installed; will not run end-to-end on serverless or CPU-only compute.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# DeepSpeed-configured training function. The DeepSpeed Distributor
# launches it across the cluster the same way TorchDistributor would.

import os
import torch
import deepspeed
from torch.utils.data import DataLoader
from torch.utils.data.distributed import DistributedSampler

# Placeholders supplied by the reader.
def build_llm_model():                       raise NotImplementedError
def load_retail_review_dataset(tokenize): raise NotImplementedError

DEEPSPEED_CONFIG = {
    "train_batch_size":             256,     # global effective batch size
    "train_micro_batch_size_per_gpu": 8,     # per-GPU micro-batch
    "gradient_accumulation_steps":   4,      # global = micro * accum * world
    "bf16":                          {"enabled": True},
    "zero_optimization": {
        "stage": 3,
        "offload_optimizer": {"device": "cpu"},   # CPU offload; NVMe on request
        "offload_param":     {"device": "cpu"},
        "overlap_comm":      True,
        "contiguous_gradients": True,
    },
    "optimizer": {
        "type": "AdamW",
        "params": {"lr": 3e-5, "betas": [0.9, 0.95], "weight_decay": 0.1},
    },
    "scheduler": {
        "type": "WarmupDecayLR",
        "params": {"warmup_num_steps": 200, "total_num_steps": 2000,
                   "warmup_min_lr": 0, "warmup_max_lr": 3e-5},
    },
}

def train_fn():
    rank       = int(os.environ["RANK"])
    world_size = int(os.environ["WORLD_SIZE"])

    base_model = build_llm_model()            # e.g., a 7B transformer

    model_engine, optimizer, _, _ = deepspeed.initialize(
        model=base_model,
        model_parameters=base_model.parameters(),
        config=DEEPSPEED_CONFIG,
    )

    dataset = load_retail_review_dataset(tokenize=True)
    sampler = DistributedSampler(dataset, num_replicas=world_size, rank=rank)
    loader  = DataLoader(dataset, batch_size=8, sampler=sampler)

    for epoch in range(3):
        sampler.set_epoch(epoch)
        for batch in loader:
            batch = {k: v.to(model_engine.device) for k, v in batch.items()}
            loss = model_engine(**batch).loss
            model_engine.backward(loss)
            model_engine.step()

        if rank == 0:
            model_engine.save_checkpoint(
                "/Volumes/main_prod/retail/checkpoints",
                tag=f"epoch_{epoch}",
            )
