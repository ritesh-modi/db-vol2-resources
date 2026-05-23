"""
Chapter 42, Listing 42.9 - An SDP pipeline that classifies and extracts fields from new reviews.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

DEPLOY WITH
-----------
This is an SDP pipeline source file. `@dlt.table` decorators
register definitions with the Spark Declarative Pipelines runtime;
`python3 this_file.py` cannot execute them. To run this file, attach
it to an SDP pipeline:

    databricks pipelines create --json '{
        "name": "ch_listing_pipeline",
        "catalog": "main",
        "target": "default",
        "libraries": [{"notebook": {"path": "<path to this file>"}}],
        "continuous": false
    }'
    databricks pipelines start-update --pipeline-id <returned-id>

Or attach it to the chapter's DAB bundle and
`databricks bundle deploy --target dev`.
"""

from _runtime import dlt  # injected by Databricks in production

# An SDP pipeline that classifies and extracts fields from new reviews.
from pyspark.sql.functions import expr

@dlt.table(
    name="gold_reviews_enriched",
    comment="Reviews + AI-classified sentiment + extracted structured fields.",
    table_properties={"quality": "gold"},
)
def gold_reviews_enriched():
    return (
        dlt.read("silver_reviews")
           .selectExpr(
               "review_id",
               "review_date",
               "review_text",
               "customer_id",
               "product_id",
               # Classification happens at pipeline run time, once per row.
               "ai_classify(review_text, "
               "array('positive','negative','neutral','escalation')) "
               "AS sentiment_label",
               # Extraction in the same pass.
               "ai_extract(review_text, "
               "'issue_type STRING, severity STRING, urgent BOOLEAN') "
               "AS extracted_fields",
           )
    )
