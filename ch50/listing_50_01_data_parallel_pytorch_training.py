"""
Chapter 50, Listing 50.1 - A data-parallel PyTorch training function. This is what
TorchDistributor replicates across every worker GPU.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER A: defines the training-function template that 50.2 launches.
Requires a GPU-enabled classic-compute cluster to actually exercise.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# A data-parallel PyTorch training function. This is what
# TorchDistributor replicates across every worker GPU.

import os
import torch
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel as DDP
from torch.utils.data import DataLoader
from torch.utils.data.distributed import DistributedSampler

# Placeholders the reader supplies for their workload. Swap these with
# real helpers (datasets, model factory, checkpoint writer, MLflow handle).
def load_retail_review_dataset(): raise NotImplementedError
def build_model():                raise NotImplementedError
def save_checkpoint(model, optimizer, epoch): raise NotImplementedError
import mlflow

def train_fn():
    # TorchDistributor sets these environment variables on every worker.
    rank       = int(os.environ["RANK"])           # 0, 1, 2, ...
    local_rank = int(os.environ["LOCAL_RANK"])     # index on this node
    world_size = int(os.environ["WORLD_SIZE"])     # total worker count

    dist.init_process_group(backend="nccl")
    torch.cuda.set_device(local_rank)
    device = torch.device(f"cuda:{local_rank}")

    # 1) Data: same dataset on every worker; the sampler shards it.
    dataset = load_retail_review_dataset()
    sampler = DistributedSampler(
        dataset, num_replicas=world_size, rank=rank, shuffle=True)
    loader = DataLoader(
        dataset, batch_size=64, sampler=sampler, num_workers=4)

    # 2) Model: full copy on every worker, wrapped in DDP.
    base_model = build_model().to(device)
    model = DDP(base_model, device_ids=[local_rank])

    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-5)
    scaler = torch.amp.GradScaler("cuda")          # torch.cuda.amp.GradScaler deprecated in torch 2.4+

    # 3) Training loop: standard PyTorch.
    for epoch in range(3):
        sampler.set_epoch(epoch)    # reshuffle consistently across ranks
        for batch in loader:
            batch = {k: v.to(device) for k, v in batch.items()}
            optimizer.zero_grad()
            with torch.amp.autocast(device_type="cuda"):
                loss = model(**batch).loss
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()

        # Rank-0 is the "leader"; it does the saving and the logging.
        if rank == 0:
            save_checkpoint(model.module, optimizer, epoch)
            mlflow.log_metric("epoch_loss", loss.item(), step=epoch)

    dist.destroy_process_group()
