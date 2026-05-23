"""
Chapter 48, Listing 48.18 - deploy_v2the seven-step operation as one executable runbook.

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


# deploy_v2.py: the seven-step operation as one executable runbook.
# Run as: databricks bundle run deploy_v2 -t prod -- --target_version 15

import argparse, time, logging
from mlflow.tracking import MlflowClient
from databricks.sdk import WorkspaceClient

log = logging.getLogger("deploy_v2")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

UC_NAME  = "main_prod.retail.recommender_model"
ENDPOINT = "retail-recommender"

ramp_schedule = [
    (97, 3),
    (75, 25),
    (50, 50),
    (0, 100),
]
hold_minutes_per_step = 30

def run(target_version: str) -> None:
    mc = MlflowClient(registry_uri="databricks-uc")
    w  = WorkspaceClient()
    # The set_split / guardrails_pass / emergency_rollback / run_rollback_drill
    # helpers are imported from the canary + guardrail listings (48.6 / 48.7),
    # which now use `w.serving_endpoints.update_config(...)` rather than the
    # legacy mlflow.deployments client.

    # 1. Eval gate (assumed done by the training pipeline; double-check tags).
    mv = mc.get_model_version(UC_NAME, target_version)
    if mv.tags.get("eval_status") != "pass":
        raise RuntimeError(f"v{target_version} has not passed eval. Abort.")

    # 2. Alias to @challenger.
    mc.set_registered_model_alias(UC_NAME, "challenger", target_version)
    log.info(f"v{target_version} tagged as @challenger.")

    # 3-5. Canary + ramp, with guardrail checks between steps.
    for champ_pct, chall_pct in ramp_schedule:
        set_split(champ_pct, chall_pct)
        log.info(f"Split {champ_pct}/{chall_pct} active; holding "
                 f"{hold_minutes_per_step} min.")
        end = time.time() + hold_minutes_per_step * 60
        while time.time() < end:
            time.sleep(5 * 60)
            if not guardrails_pass(ENDPOINT, since_minutes=5):
                log.error("Guardrail failed; rolling back.")
                emergency_rollback(ENDPOINT, "canary_ramp_guardrail")
                raise SystemExit(2)

    # 6. Alias move to @prod.
    mc.set_registered_model_alias(UC_NAME, "prod", target_version)
    mc.delete_registered_model_alias(UC_NAME, "challenger")
    # Also collapse the served_entities to just champion pointing at @prod.
    set_split(100, 0)
    log.info(f"v{target_version} is now @prod.")

    # 7. Rollback drill on the dev endpoint; never on prod.
    run_rollback_drill()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--target_version", required=True)
    args = parser.parse_args()
    run(args.target_version)
