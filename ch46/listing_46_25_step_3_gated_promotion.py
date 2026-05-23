"""
Chapter 46, Listing 46.25 - Step 3: a gated promotion. Runs after manual or automated approval.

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


# Step 3: a gated promotion. Runs after manual or automated approval.
# Compares the challenger to the current @prod and only promotes if the
# eval metrics do not regress beyond threshold.

def gated_promote(name: str = UC_NAME,
                  from_alias: str = "challenger",
                  to_alias:   str = "prod",
                  min_ndcg_delta: float = -0.005,
                  min_auc_delta:  float = -0.01):
    client = MlflowClient()

    # Current and candidate versions.
    try:
        old_v = client.get_model_version_by_alias(name, to_alias).version
    except mlflow.exceptions.RestException:
        old_v = None   # first-ever promotion

    new_v = client.get_model_version_by_alias(name, from_alias).version
    if old_v and old_v == new_v:
        raise RuntimeError("Challenger already matches prod.")

    # Compare eval tags (already populated in step 2).
    def eval_tags(version):
        mv = client.get_model_version(name, version)
        return {k.removeprefix("eval_"): float(v)
                for k, v in mv.tags.items() if k.startswith("eval_")}

    new_m = eval_tags(new_v)
    old_m = eval_tags(old_v) if old_v else {"ndcg_at_10": 0, "val_auc": 0}

    checks = {
        "ndcg_at_10": min_ndcg_delta,
        "val_auc":    min_auc_delta,
    }
    for metric, min_delta in checks.items():
        delta = new_m.get(metric, 0) - old_m.get(metric, 0)
        if delta < min_delta:
            raise RuntimeError(
                f"Promotion blocked: {metric} delta {delta:+.4f} below "
                f"threshold {min_delta}."
            )

    client.set_registered_model_alias(name, to_alias, new_v)
    print(f"Promoted v{new_v} to @{to_alias} (from @{from_alias}).")

gated_promote()
