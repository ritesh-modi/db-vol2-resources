"""
Chapter 54, Listing 54.6 - Review triage SDP pipeline (Agent Bricks via ai_query).

Deploy as part of an SDP pipeline (separate from the orders/clicks
pipeline; reviews have their own refresh cadence). The pipeline reads
from a pre-existing silver_reviews_clean table, invokes two Agent Bricks
endpoints through `ai_query` (one classifier, one extractor), joins the
results into a single enriched gold table, and writes escalation rows
to a support-queue table that the app (listing 54.8) surfaces to the
team.

Agent Bricks endpoints referenced:
  - retail-sentiment         (classifier: positive / neutral / escalation)
  - retail-review-extractor  (extractor:  issue_type, severity, ...)
Both must exist before this pipeline runs (created via the Agent Bricks
UI; see Chapter 51).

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

from pyspark.sql import functions as F

from _runtime import dlt  # injected by Databricks in production


# The review-triage pipeline. One SDP transformation; two Brick calls.
@dlt.table(
    name="gold_reviews_enriched",
    comment="Reviews tagged (sentiment) and extracted (fields).",
    table_properties={"quality": "gold"},
)
def gold_reviews_enriched():
    return (
        dlt.read("silver_reviews_clean")
        .withColumn(
            "sentiment",
            F.expr(
                "ai_query('retail-sentiment', "
                "named_struct('text', review_text)).label"
            ),
        )
        .withColumn(
            "fields",
            F.expr(
                "ai_query('retail-review-extractor', "
                "named_struct('text', review_text))"
            ),
        )
        .select(
            "review_id", "customer_id", "product_id", "review_date",
            "review_text", "sentiment",
            F.col("fields.issue_type").alias("issue_type"),
            F.col("fields.severity").alias("severity"),
            F.col("fields.refund_requested").alias("refund_requested"),
            F.col("fields.product_mentioned").alias("product_mentioned"),
        )
    )


@dlt.table(name="support_queue_escalations")
def support_queue_escalations():
    return (
        dlt.read("gold_reviews_enriched")
        .filter("sentiment = 'escalation' OR severity >= 4")
    )
