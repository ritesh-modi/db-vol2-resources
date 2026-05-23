"""
Chapter 51, Listing 51.3 - Inspect what the platform built.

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


# Inspect what the platform built.
#
# Real SDK shape (databricks-sdk 0.110.0):
#   * `w.agent_bricks.get_custom_llm(name)` returns a `CustomLlm` object.
#   * The CustomLlm has these fields and only these fields:
#       name, instructions, id, creator, creation_time,
#       endpoint_name, datasets, guidelines, agent_artifact_path,
#       optimization_state  (State enum: CREATED, PENDING, RUNNING,
#                            COMPLETED, FAILED, CANCELLED)
#   * The earlier-draft methods `brick.status()`, `brick.configuration()`,
#     `brick.metrics()`, `brick.borderline_cases()`, `brick.frontier()` are
#     pedagogical inventions — none of them exist on `CustomLlm` in 0.110.0.
#     The platform DOES produce metrics, frontier configurations, and
#     borderline-case sets internally; they are visible in the Agent Bricks
#     UI but not yet exposed through the typed SDK.
#
# To see metrics + the evaluation panel: open the Agent Bricks page for the
# brick in the workspace. To monitor progress programmatically, poll
# `optimization_state` and the `endpoint_name` field (which gets populated
# when training completes).

from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

brick = w.agent_bricks.get_custom_llm(name="retail-sentiment-classifier")

print(f"name:               {brick.name}")
print(f"id:                 {brick.id}")
print(f"creator:            {brick.creator}")
print(f"creation_time:      {brick.creation_time}")
print(f"optimization_state: {brick.optimization_state}")
print(f"endpoint_name:      {brick.endpoint_name}")
print(f"datasets:           {len(brick.datasets or [])} table(s)")
for ds in (brick.datasets or []):
    print(f"  - {ds.table.table_path}  request={ds.table.request_col}"
          f"  response={ds.table.response_col}")
print(f"guidelines:         {len(brick.guidelines or [])} guideline(s)")
for g in (brick.guidelines or []):
    print(f"  - {g}")

# When `optimization_state == State.COMPLETED`, the brick has a serving
# endpoint and is queryable like any other Model Serving endpoint:
#
#   if brick.optimization_state == State.COMPLETED:
#       resp = w.serving_endpoints.query(
#           name=brick.endpoint_name,
#           dataframe_records=[{"review_text": "Arrived broken, refund please"}],
#       )
