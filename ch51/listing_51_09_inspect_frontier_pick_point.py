"""
Chapter 51, Listing 51.9 - Inspect the frontier and pick a point programmatically.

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


# Inspect the cost/quality frontier and pick a point.
#
# Real SDK shape: `brick.frontier()` and `brick.pin_operating_point()` do
# not exist on `CustomLlm` in databricks-sdk 0.110.0. Agent Bricks DOES
# explore a cost/quality frontier internally — `start_optimize` is what
# triggers that exploration — and the resulting candidates ARE visible in
# the Agent Bricks UI as the "Operating points" panel. But neither the
# frontier list nor the pin-this-point command is yet exposed through the
# typed SDK.
#
# Two practical patterns until the SDK catches up:
#
# (A) Drive the operating-point choice through the UI. Open the brick's
#     page, look at the Operating points panel, click the chosen point,
#     and the platform updates the served endpoint behind `endpoint_name`.
#
# (B) For programmatic control, set the quality target as a guideline and
#     let the tuning loop choose. This is the same lever the platform uses
#     internally; it just makes the trade-off explicit in natural language.
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

QUALITY_FLOOR = 0.88
w.agent_bricks.update_custom_llm(
    name="retail-sentiment-classifier",
    guidelines=[
        # ... carry forward the existing guidelines ...
        f"Target macro-F1 of at least {QUALITY_FLOOR:.2f} on the held-out "
        f"split. Below that, prefer a smaller / cheaper configuration even "
        f"if it pushes recall down on the lower-cost classes.",
    ],
)
w.agent_bricks.start_optimize(name="retail-sentiment-classifier")
print("re-optimization triggered; check the Agent Bricks UI for the "
      "current operating-point selection.")
