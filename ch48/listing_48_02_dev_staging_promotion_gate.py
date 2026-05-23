"""
Chapter 48, Listing 48.2 - The dev-to-staging promotion gate. Runs after every training job.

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


# The dev-to-staging promotion gate. Runs after every training job.
# Reads the new version's eval results from tags; compares to current
# @staging; advances if the new version clears the bar.

import mlflow
from mlflow.tracking import MlflowClient
client = MlflowClient()

UC_NAME = "main_prod.retail.recommender_model"

def promote_dev_to_staging(min_auc_delta: float = -0.005,
                           min_ndcg_delta: float = -0.003) -> None:
    '''Move @staging to the current @dev if evaluation passes.'''
    dev = client.get_model_version_by_alias(UC_NAME, "dev")

    # Read the eval tags left by the evaluation job.
    dev_tags = {k.removeprefix("eval_"): float(v)
                for k, v in dev.tags.items() if k.startswith("eval_")}
    required = {"auc", "ndcg_at_10"}
    missing = required - set(dev_tags)
    if missing:
        raise RuntimeError(
            f"Version {dev.version} missing eval tags: {missing}. "
            f"The evaluation job must run before promotion."
        )

    # Compare to the current @staging, if any.
    try:
        staging = client.get_model_version_by_alias(UC_NAME, "staging")
        stg_tags = {k.removeprefix("eval_"): float(v)
                    for k, v in staging.tags.items() if k.startswith("eval_")}
        deltas = {m: dev_tags[m] - stg_tags.get(m, 0.0) for m in dev_tags}

        if deltas["auc"]        < min_auc_delta:  raise Regression("auc",  deltas["auc"])
        if deltas["ndcg_at_10"] < min_ndcg_delta: raise Regression("ndcg", deltas["ndcg_at_10"])

    except mlflow.exceptions.RestException:
        pass   # first-ever promotion; nothing to compare against

    client.set_registered_model_alias(UC_NAME, "staging", dev.version)
    client.set_model_version_tag(UC_NAME, dev.version,
                                 "promoted_to_staging_at",
                                 str(mlflow.utils.time.get_current_time_millis()))
    print(f"Promoted v{dev.version} from @dev to @staging.")


class Regression(Exception):
    def __init__(self, metric, delta):
        super().__init__(f"{metric} regressed by {abs(delta):.4f}; "
                         f"refusing to promote.")
