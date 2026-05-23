"""
Chapter 54, Listing 54.2 - Silver cleanup + gold aggregates (SDP).

Deploy as part of the same SDP pipeline as listing 54.1. Reads from the
bronze tables created there, applies data-quality expectations, and
produces gold-level aggregates used by both the feature pipeline
(listing 54.3) and downstream dashboards.

Expectation modes used:
  - expect_or_drop: rows failing the rule are silently dropped to silver.
  - expect_or_fail: a rule violation fails the pipeline run (used for a
    format rule where a violation indicates an upstream bug).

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


# Silver layer: clean, dedupe, enforce expectations, widen types.
@dlt.table(name="silver_click_events")
@dlt.expect_or_drop("has_user",     "user_id IS NOT NULL")
@dlt.expect_or_drop("has_event_ts", "event_ts IS NOT NULL")
@dlt.expect_or_fail("valid_session", "session_id RLIKE '^[a-f0-9-]{36}$'")
def silver_click_events():
    return (
        dlt.read_stream("bronze_click_events")
        .dropDuplicates(["event_id"])
        .withColumn("event_ts", F.to_timestamp("event_ts"))
        .select(
            "event_id", "user_id", "session_id",
            "event_ts", "event_type", "product_id",
            "price_inr",
        )
    )


@dlt.table(name="silver_orders")
@dlt.expect_or_drop("has_order_id", "order_id IS NOT NULL")
@dlt.expect_or_drop("has_total",    "total_amount_inr IS NOT NULL")
def silver_orders():
    return (
        dlt.read_stream("bronze_orders")
        .filter(F.col("_change_type").isin("insert", "update"))
        .select(
            "order_id", "user_id", "product_id",
            "quantity", "total_amount_inr",
            F.to_timestamp("order_ts").alias("order_ts"),
            "status",
        )
    )


# Gold: the business-ready aggregates and the feature-candidate table.
@dlt.table(
    name="gold_user_daily_activity",
    comment="Per-user daily activity; feeds user features and dashboards.",
)
def gold_user_daily_activity():
    clicks = dlt.read("silver_click_events")
    orders = dlt.read("silver_orders").filter(F.col("status") == "completed")

    user_day = (
        clicks
        .groupBy("user_id", F.to_date("event_ts").alias("activity_date"))
        .agg(
            F.count("*").alias("click_count"),
            F.countDistinct("session_id").alias("session_count"),
        )
    )
    orders_day = (
        orders
        .groupBy("user_id", F.to_date("order_ts").alias("activity_date"))
        .agg(
            F.count("*").alias("orders_count"),
            F.sum("total_amount_inr").alias("spend_inr"),
        )
    )
    return (
        user_day
        .join(orders_day, ["user_id", "activity_date"], "outer")
        .na.fill({
            "click_count":   0,
            "session_count": 0,
            "orders_count":  0,
            "spend_inr":     0.0,
        })
    )
