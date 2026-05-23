"""
Chapter 48, Listing 48.6 - Canary roll-out in four steps.

Uses the shipped `WorkspaceClient.serving_endpoints.update_config(...)` API.
Aliases are resolved to concrete versions before the call — the serving
SDK has no `entity_alias` field.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first.

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-sdk mlflow
"""

from _setup_chapter import bootstrap
bootstrap()

import time
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import (
    ServedEntityInput, TrafficConfig, Route,
)
from mlflow.tracking import MlflowClient

UC_NAME  = "main_prod.retail.recommender_model"
ENDPOINT = "retail-recommender"

w  = WorkspaceClient()
mc = MlflowClient(registry_uri="databricks-uc")


def set_split(champion_pct: int, challenger_pct: int) -> None:
    """Re-point traffic between champion and challenger."""
    assert champion_pct + challenger_pct == 100, "Percentages must sum to 100."
    champ_v = mc.get_model_version_by_alias(UC_NAME, "prod").version
    chall_v = mc.get_model_version_by_alias(UC_NAME, "challenger").version

    w.serving_endpoints.update_config(
        name=ENDPOINT,
        served_entities=[
            ServedEntityInput(
                name="champion",   entity_name=UC_NAME, entity_version=champ_v,
                workload_size="Small", workload_type="CPU",
                min_provisioned_concurrency=2, max_provisioned_concurrency=16,
                scale_to_zero_enabled=False,
            ),
            ServedEntityInput(
                name="challenger", entity_name=UC_NAME, entity_version=chall_v,
                workload_size="Small", workload_type="CPU",
                min_provisioned_concurrency=1, max_provisioned_concurrency=4,
                scale_to_zero_enabled=False,
            ),
        ],
        traffic_config=TrafficConfig(routes=[
            Route(served_model_name="champion",   traffic_percentage=champion_pct),
            Route(served_model_name="challenger", traffic_percentage=challenger_pct),
        ]),
    )
    print(f"Split set to {champion_pct}/{challenger_pct}.")


# Canary ramp: 3% -> 25% -> 50% -> 100%, with pauses for guardrail checks.
RAMP = [(97, 3), (75, 25), (50, 50), (0, 100)]
for champ, chall in RAMP:
    set_split(champ, chall)
    # The guardrail check lives in the next section. If it fails, roll back.
    assert guardrails_pass(ENDPOINT, since_minutes=30), \
        f"Guardrails failed at {champ}/{chall}; rolling back."
    # Hold this level for a while before ramping up.
    time.sleep(30 * 60)

# After 100/0 in favor of the challenger, promote the alias and retire
# the traffic split.
new_v = mc.get_model_version_by_alias(UC_NAME, "challenger").version
mc.set_registered_model_alias(UC_NAME, "prod", new_v)
mc.delete_registered_model_alias(UC_NAME, "challenger")
