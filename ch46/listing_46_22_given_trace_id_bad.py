"""
Chapter 46, Listing 46.22 - Given a trace_id from a bad production call, trace back to the run.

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

# Given a trace_id from a bad production call, trace back to the run.
from mlflow.tracking import MlflowClient
client = MlflowClient()

def forensic_trace(trace_id: str, endpoint: str = "retail-recommender") -> dict:
    # 1) Read the trace from the serving endpoint's inference table.
    inf = spark.sql(f'''
        SELECT model_name, status_code, request_time,
               input_token_count, output_token_count, user AS caller
        FROM main_prod.retail_ops.retail_recommender_inference_payload
        WHERE trace_id = '{trace_id}'
    ''').collect()[0]
    model_entity = inf.model_name   # e.g. 'main_prod.retail.recommender_model'

    # 2) Which version was actually answering? The inference row records
    # the served_entity_version at the time of the call.
    version = inf.served_entity_version

    # 3) What run produced that version?
    mv = client.get_model_version(name=model_entity, version=version)
    run_id = mv.run_id

    # 4) The training run.
    run = client.get_run(run_id)

    return {
        "trace_id":      trace_id,
        "caller":        inf.caller,
        "endpoint":      endpoint,
        "model":         model_entity,
        "version":       version,
        "run_id":        run_id,
        "experiment":    run.info.experiment_id,
        "train_params":  run.data.params,
        "train_metrics": run.data.metrics,
        "train_tags":    run.data.tags,
    }

report = forensic_trace(trace_id="t_abc123")
print(report)
