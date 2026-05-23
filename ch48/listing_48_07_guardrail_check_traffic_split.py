"""
Chapter 48, Listing 48.7 - The guardrail check that traffic-split code calls before each ramp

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

# The guardrail check that traffic-split code calls before each ramp
# step. Returns True if safe to proceed, False if we should roll back.
# The query reads the inference table; guardrail thresholds are config.

from mlflow.tracking import MlflowClient
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.serving import (
    ServedEntityInput, TrafficConfig, Route,
)

mc = MlflowClient(registry_uri="databricks-uc")
w  = WorkspaceClient()

UC_NAME  = "main_prod.retail.recommender_model"
ENDPOINT = "retail-recommender"

GUARDRAILS = {
    # metric_name: (expression, max_relative_regression)
    "error_rate":     ("avg(CASE WHEN status_code >= 500 THEN 1 ELSE 0 END)", 2.0),
    "latency_p95":    ("percentile_approx(execution_duration_ms, 0.95)",       0.30),
    "refusal_rate":   ("avg(CASE WHEN response like '%do not answer%' THEN 1 ELSE 0 END)", 3.0),
}

def guardrails_pass(endpoint: str, since_minutes: int = 30) -> bool:
    '''Compare challenger to champion on each guardrail. Return False on
    any violation.'''
    results = {}
    for metric, (expr, max_reg) in GUARDRAILS.items():
        row = spark.sql(f'''
            SELECT served_entity_name AS arm,
                   {expr} AS val
            FROM main_prod.retail_ops.recommender_inference_payload
            WHERE request_time >= current_timestamp() - INTERVAL {since_minutes} MINUTES
              AND served_entity_name IN ('champion', 'challenger')
            GROUP BY served_entity_name
        ''').collect()
        vals = {r["arm"]: r["val"] for r in row}
        champ = float(vals.get("champion") or 0.0)
        chall = float(vals.get("challenger") or 0.0)
        if champ == 0:
            continue   # not enough data yet; skip
        relative = (chall - champ) / champ
        results[metric] = (champ, chall, relative)
        if relative > max_reg:
            print(f"GUARDRAIL VIOLATED: {metric} = {chall:.4f} "
                  f"(champion: {champ:.4f}, {relative*100:.1f}% higher)")
            return False

    print(f"Guardrails pass. {results}")
    return True


def emergency_rollback(endpoint: str, reason: str) -> None:
    '''Move 100% of traffic to the champion; clear the challenger.'''
    champion_v = mc.get_model_version_by_alias(UC_NAME, "prod").version
    w.serving_endpoints.update_config(
        name=endpoint,
        served_entities=[
            ServedEntityInput(
                name="champion", entity_name=UC_NAME, entity_version=champion_v,
                workload_size="Small", workload_type="CPU",
                min_provisioned_concurrency=2, max_provisioned_concurrency=16,
                scale_to_zero_enabled=False,
            ),
        ],
        traffic_config=TrafficConfig(routes=[
            Route(served_model_name="champion", traffic_percentage=100),
        ]),
    )
    # Tag the challenger version so the next promotion knows to skip it.
    challenger = mc.get_model_version_by_alias(UC_NAME, "challenger")
    mc.set_model_version_tag(UC_NAME, challenger.version,
                             "rollback_reason", reason)
    mc.set_model_version_tag(UC_NAME, challenger.version,
                             "do_not_promote", "true")
    mc.delete_registered_model_alias(UC_NAME, "challenger")
    print(f"Rolled back: challenger v{challenger.version} tagged. "
          f"Reason: {reason}")
