"""
Chapter 51, Listing 51.5 - Programmatically enqueue borderline cases for review.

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


# Programmatically enqueue borderline cases for review.
#
# Real SDK shape: there is no `brick.review_queue(...)`,
# `brick.submit_review_labels(...)`, or `brick.retune()` on `CustomLlm`.
# Borderline-case review for Agent Bricks today lives in the Agent Bricks
# UI panel; the SDK does not expose a typed review-queue surface.
#
# The closest programmatic pattern: append corrected (review_text, label)
# rows back into the same seed Delta table the brick was created from,
# then call `start_optimize(...)` again to retune on the augmented data.
# This is the same loop the UI uses under the hood — it just lacks the
# pre-baked queue-of-borderline-cases endpoint.

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.sql import StatementState
import time

w = WorkspaceClient()

brick = w.agent_bricks.get_custom_llm(name="retail-sentiment-classifier")
print(f"brick state: {brick.optimization_state}; endpoint: {brick.endpoint_name}")

# 1. Collect reviewer-corrected labels somewhere accessible (a UC table, a
#    notebook variable, a JSON file). The format you choose is yours; what
#    matters is that the rows are (review_text, label) pairs.
corrections = [
    ("Returned for wrong size, customer service was helpful", "neutral"),
    ("Item never arrived after a month",                       "escalation"),
    ("Adequate quality but overpriced",                        "neutral"),
]

# 2. Append them to the seed table the brick was trained on. The brick's
#    `datasets[0].table.table_path` records which table that is.
seed_table = brick.datasets[0].table.table_path  # e.g. main_prod.retail.sentiment_seed
def run(stmt):
    r = w.statement_execution.execute_statement(
        statement=stmt, warehouse_id="<your_warehouse_id>", wait_timeout="50s")
    while r.status.state in (StatementState.RUNNING, StatementState.PENDING):
        time.sleep(2); r = w.statement_execution.get_statement(r.statement_id)
    return r

values = ", ".join(
    f"(NULL, '{txt.replace(chr(39), chr(39)+chr(39))}', '{lbl}')"
    for txt, lbl in corrections
)
run(f"INSERT INTO {seed_table} (review_id, review_text, label) VALUES {values}")
print(f"appended {len(corrections)} reviewer corrections to {seed_table}")

# 3. Kick off a retune. start_optimize re-runs the tuning loop against the
#    augmented dataset; poll `optimization_state` to wait for completion.
w.agent_bricks.start_optimize(name="retail-sentiment-classifier")
