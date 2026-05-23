"""
Chapter 51, Listing 51.8 - Attach a custom metric to the Classification Brick: false negatives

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


# Express the business-cost trade-off (false negatives on 'escalation' get
# weighted 2x) as a `guideline` instead of a custom metric.
#
# Real SDK shape: `w.agent_bricks.update_custom_llm(...)` has parameters
# `name`, `instructions`, `agent_artifact_path`, `datasets`, `guidelines`.
# There is NO `custom_metrics` field, and `databricks.agents.CustomMetric`
# is a fictional class — neither name nor type. Agent Bricks does not
# expose user-defined evaluation metrics through the typed SDK in 0.110.0.
#
# The practical pattern: add a guideline that biases the tuning loop
# toward the same outcome (precision on the costly class) and re-evaluate
# in the UI's metrics panel. For metrics you want to enforce externally,
# use mlflow.evaluate (Chapter 46.14) on the brick's serving endpoint.

from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

w.agent_bricks.update_custom_llm(
    name="retail-sentiment-classifier",
    guidelines=[
        # The original guidelines from 51.2 — update_custom_llm replaces
        # the whole list per call, so re-pass them.
        "Use 'neutral' only for reviews that are factually descriptive "
        "with no strong sentiment.",
        "Only use 'escalation' when the customer explicitly demands "
        "intervention (missing item, refund demand, escalation request).",
        "Never invent a fifth label; if the review doesn't fit one of the "
        "four, default to 'neutral'.",

        # New cost-aware guideline: prefer false positives over false
        # negatives on 'escalation'. Tuned by the platform internally.
        "Recall on the 'escalation' class is more important than precision. "
        "If the review is ambiguous between 'escalation' and another label "
        "(e.g., 'negative'), prefer 'escalation'. The business cost of "
        "missing a real escalation is roughly 2x the cost of over-flagging.",
    ],
)
print("guideline added; trigger a re-tune to apply it:")
print("  w.agent_bricks.start_optimize(name='retail-sentiment-classifier')")
