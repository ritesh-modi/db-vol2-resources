"""
Chapter 42, Listing 42.12 - jobs/pipelines/retail_reviews_enrichment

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

# jobs/pipelines/retail_reviews_enrichment.py
# SDP pipeline that enriches bronze reviews with AI-classified fields.
from pyspark.sql.functions import expr

@dlt.view(comment="Review text cleaned and grammar-fixed.")
def silver_reviews():
    return (
        dlt.read_stream("bronze_reviews")
           .selectExpr(
               "review_id",
               "customer_id",
               "product_id",
               "review_date",
               # ai_fix_grammar cleans typos so downstream AI calls see clean input.
               "ai_fix_grammar(review_text) AS review_text",
               "source_channel"
           )
    )

@dlt.table(
    name="gold_reviews_enriched",
    comment="Reviews with AI-derived sentiment, issue, and escalation fields.",
    table_properties={"quality": "gold"},
)
@dlt.expect_or_drop("has_review_text", "review_text IS NOT NULL AND length(review_text) > 20")
def gold_reviews_enriched():
    return (
        dlt.read("silver_reviews")
           .selectExpr(
               "review_id",
               "customer_id",
               "product_id",
               "review_date",
               "review_text",
               "source_channel",
               # Sentiment: classify against a fixed label set.
               "ai_classify("
               "  review_text, "
               "  array('positive','negative','neutral','escalation')"
               ") AS sentiment_label",
               # Structured fields: pull issue type, severity, and urgency.
               "ai_extract("
               "  review_text, "
               "  'issue_type STRING COMMENT \"One of: defect, shipping, billing, feature, other\", "
               "   severity STRING COMMENT \"One of: low, medium, high\", "
               "   urgent BOOLEAN COMMENT \"TRUE if customer mentions time-sensitivity\"'"
               ") AS fields",
               # Escalation flag: reviews that are BOTH negative AND urgent.
               # Compute from the two above rather than a separate AI call.
               "(sentiment_label = 'escalation' OR fields.urgent = TRUE) AS needs_escalation",
               # Human-readable summary for the service dashboard.
               "ai_gen("
               "  'Summarize this review in one sentence for an agent: ' || review_text"
               ") AS summary"
           )
    )

@dlt.table(
    name="gold_reviews_escalations",
    comment="Reviews flagged for escalation; feeds the alerting channel.",
)
def gold_reviews_escalations():
    return (
        dlt.read("gold_reviews_enriched")
           .where("needs_escalation = TRUE")
           .selectExpr(
               "review_id", "customer_id", "product_id",
               "review_date", "review_text",
               "summary",
               "fields.issue_type AS issue_type",
               "fields.severity  AS severity"
           )
    )
