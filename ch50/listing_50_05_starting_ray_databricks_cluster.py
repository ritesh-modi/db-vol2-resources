"""
Chapter 50, Listing 50.5 - Starting Ray on a Databricks cluster.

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

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# Starting Ray on a Databricks cluster.
# First enable Ray on the cluster (one-time setup in cluster config).
# Then connect from a notebook or job.

from ray.util.spark import setup_ray_cluster, shutdown_ray_cluster
import ray

setup_ray_cluster(
    max_worker_nodes=4,
    num_gpus_worker_node=1,
    num_cpus_worker_node=8,
    collect_log_to_path="/Volumes/main_prod/logs/ray",
)

ray.init(ignore_reinit_error=True)

# Remote task: runs on some worker, returns a future.
@ray.remote
def expensive(x):
    import time; time.sleep(1)
    return x * x

futures = [expensive.remote(i) for i in range(20)]
results = ray.get(futures)      # blocks until all 20 finish
print(results)

# Remote actor: stateful worker living on the cluster.
@ray.remote
class Counter:
    def __init__(self): self.n = 0
    def inc(self, by: int = 1): self.n += by; return self.n

c = Counter.remote()
ray.get([c.inc.remote(1) for _ in range(100)])
print(ray.get(c.inc.remote(0)))   # 100

shutdown_ray_cluster()
