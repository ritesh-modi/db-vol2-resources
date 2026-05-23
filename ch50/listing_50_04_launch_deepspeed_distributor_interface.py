"""
Chapter 50, Listing 50.4 - Launch with DeepSpeed Distributor.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: DeepspeedTorchDistributor's constructor uses **camelCase** kwargs
(`numGpus`, `nnodes`, `localMode`, `useGpu`, `deepspeedConfig`) — verify
by `inspect.signature(DeepspeedTorchDistributor)`. The snake_case form
the chapter previously taught (`num_processes`, `local_mode`, `use_gpu`,
`deepspeed_config`) raises `TypeError: got an unexpected keyword
argument`.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

from listing_50_03_deepspeed_configured_training_function import (
    train_fn, DEEPSPEED_CONFIG,
)


# Launch with DeepSpeed Distributor. Interface mirrors TorchDistributor
# in spirit, but the kwarg names differ (camelCase vs snake_case).
from pyspark.ml.deepspeed.deepspeed_distributor import DeepspeedTorchDistributor

distributor = DeepspeedTorchDistributor(
    numGpus=4,                       # GPUs per node
    nnodes=2,                        # number of worker nodes (total = numGpus * nnodes)
    localMode=False,
    useGpu=True,
    deepspeedConfig=DEEPSPEED_CONFIG,
)

distributor.run(train_fn)
