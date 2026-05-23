"""
Chapter 50, Listing 50.2 - Launch the training function across the cluster. One call.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: TorchDistributor only runs end-to-end on a GPU-enabled classic-compute
cluster. On serverless or CPU-only compute, it raises (or local_mode=True
will run on the driver as a smoke test).
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

from listing_50_01_data_parallel_pytorch_training import train_fn


# Launch the training function across the cluster. One call.
# num_processes is the total number of worker ranks; local_mode is the
# single-node mode for development (useful for smoke testing).
from pyspark.ml.torch.distributor import TorchDistributor

distributor = TorchDistributor(
    num_processes=8,             # 8 GPU workers across the cluster
    local_mode=False,            # False = use cluster workers
    use_gpu=True,
)

distributor.run(train_fn)

# For development: local_mode=True runs on the driver, useful for
# catching bugs before paying for a cluster.
# For large runs: num_processes can be any number up to cluster capacity;
# TorchDistributor will lay them out one-per-GPU across the worker nodes.
