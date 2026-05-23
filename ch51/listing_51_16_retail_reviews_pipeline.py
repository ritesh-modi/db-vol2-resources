"""
Chapter 51, Listing 51.16 - retail_reviews_pipeline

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

# retail_reviews_pipeline.py
# SDP pipeline. Runs continuously; tags every new review as it lands.
from pyspark.sql import functions as F

SRC = "main_prod.retail.raw_reviews"

@dlt.table(
    name="silver_reviews_clean",
    comment="Raw reviews, validated and typed.",
)
@dlt.expect_or_drop("has_text",
                    "review_text IS NOT NULL AND length(review_text) > 10")
@dlt.expect_or_drop("has_id",
                    "review_id IS NOT NULL")
def silver_reviews_clean():
    return dlt.read_stream(SRC).select(
        "review_id", "customer_id", "product_id",
        F.coalesce("review_text", F.lit("")).alias("review_text"),
        "review_date",
    )

@dlt.table(
    name="gold_reviews_enriched",
    comment="Reviews tagged (sentiment) and extracted (fields).",
    table_properties={"quality": "gold"},
)
def gold_reviews_enriched():
    return (dlt.read("silver_reviews_clean")
        .withColumn("sentiment_out", F.expr(
            "ai_query('retail-sentiment', "
            "named_struct('text', review_text))"
        ))
        .withColumn("extracted_out", F.expr(
            "ai_query('retail-review-extractor', "
            "named_struct('text', review_text))"
        ))
        .select(
            "review_id", "customer_id", "product_id", "review_date",
            "review_text",
            F.col("sentiment_out.label").alias("sentiment"),
            F.col("sentiment_out.confidence").alias("sentiment_confidence"),
            F.col("extracted_out.issue_type").alias("issue_type"),
            F.col("extracted_out.severity").alias("severity"),
            F.col("extracted_out.refund_requested").alias("refund_requested"),
            F.col("extracted_out.product_mentioned").alias("product_mentioned"),
            F.col("extracted_out.sku").alias("sku"),
        ))

@dlt.table(
    name="support_queue_escalations",
    comment="Reviews flagged for immediate support attention.",
)
def support_queue_escalations():
    return (dlt.read("gold_reviews_enriched")
        .filter("sentiment = 'escalation' OR severity >= 4")
        .select(
            "review_id", "customer_id", "product_id",
            "review_text", "issue_type", "severity",
            "refund_requested",
            F.current_timestamp().alias("routed_at"),
        ))
