"""
Chapter 51, Listing 51.6 - Create an Information Extraction Brick from a schema.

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


# Create an Information Extraction Brick.
#
# Real SDK shape: the Agent Bricks API has ONE create method, no `template=`
# selector, and no typed `SchemaField` class. The chapter's earlier draft
# imported `from databricks.agents import AgentBricks, SchemaField` — both
# names are fictional in that module. Information extraction is expressed
# by encoding the target JSON schema in the natural-language `instructions`
# argument; the seed table's `response_col` carries the JSON-serialized
# ground-truth extractions.
#
# The brick learns: given a review (request_col), produce a JSON object
# that matches the documented schema (response_col).

import json
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.agentbricks import Dataset, Table

w = WorkspaceClient()

# Document the target JSON schema as part of the natural-language brief.
# The Agent Bricks tuning loop uses this together with the seed examples to
# learn the extraction pattern.
EXTRACTION_SCHEMA_DOC = """
Output a JSON object with these fields:

- product_mentioned (string | null): Product name the review is about. Use
  the exact text from the review; do not normalize. Null if no product is
  mentioned.
- sku (string | null): Product identifier, if the review explicitly states
  one. Format: A-NNNN or SKU-NNNN. Null if absent.
- issue_type (enum, required): one of "damaged", "missing", "wrong_item",
  "late", "no_issue", "other". For positive or neutral reviews, use
  "no_issue".
- severity (integer 1-5, required): 1=minor 5=severe. For no_issue
  reviews, return 1.
- refund_requested (boolean, required): true iff the customer explicitly
  asks for a refund.
"""

brick = w.agent_bricks.create_custom_llm(
    name="retail-review-extractor",
    instructions=(
        "You are a structured-extraction agent for retail product reviews. "
        "For each review, produce a single JSON object that conforms to the "
        "schema below. Return ONLY the JSON object — no prose, no markdown, "
        "no fences.\n" + EXTRACTION_SCHEMA_DOC
    ),
    datasets=[
        # The seed table; response_col is the JSON-serialized ground truth.
        Dataset(table=Table(
            table_path   = "main_prod.retail.review_extraction_seed",
            request_col  = "review_text",
            response_col = "extracted_json",
        )),
    ],
    guidelines=[
        "Always emit valid JSON; never wrap in ``` fences.",
        "For severity, prefer 1-2 for mild issues, 3 for moderate, 4-5 for "
        "issues that involve money loss or safety.",
        "Match SKUs case-sensitively from the review text; do not invent.",
    ],
)
print(f"Extraction brick: id={brick.id}  state={brick.optimization_state}")
