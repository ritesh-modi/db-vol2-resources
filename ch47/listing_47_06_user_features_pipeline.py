"""
Chapter 47, Listing 47.6 - user_features_pipeline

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

# user_features_pipeline.py
# Deploy with: databricks bundle deploy -t prod
#
# Source table: main_prod.retail.orders (bronze, CDF-enabled)
# Target table: main_prod.retail.user_features_gold (feature table base)
from pyspark.sql import functions as F
from pyspark.sql.window import Window

SRC = "main_prod.retail.orders"

@dlt.table(
    name="silver_completed_orders",
    comment="Orders in completed/returned status, cleaned and typed.",
    table_properties={"quality": "silver"},
)
@dlt.expect_or_drop("has_user",   "user_id IS NOT NULL")
@dlt.expect_or_drop("has_amount", "total_amount_inr IS NOT NULL "
                                  "AND total_amount_inr >= 0")
@dlt.expect_or_drop("has_ts",     "order_ts IS NOT NULL")
def silver_completed_orders():
    return (dlt.read_stream(SRC)
        .filter(F.col("status").isin("completed", "returned")))

@dlt.table(
    name="gold_user_behavior_recent",
    comment="30-day rolling aggregates by user.",
    table_properties={"quality": "gold"},
)
def gold_user_behavior_recent():
    return (dlt.read("silver_completed_orders")
        .filter(F.col("order_ts") >= F.current_timestamp()
                                     - F.expr("INTERVAL 30 DAYS"))
        .groupBy("user_id")
        .agg(
            F.count("*").alias("orders_30d"),
            F.sum("total_amount_inr").alias("spend_30d"),
        ))

@dlt.table(
    name="gold_user_behavior_lifetime",
    comment="Lifetime per-user aggregates.",
)
def gold_user_behavior_lifetime():
    return (dlt.read("silver_completed_orders")
        .groupBy("user_id")
        .agg(
            F.sum("total_amount_inr").alias("lifetime_spend"),
            F.max("order_ts").alias("last_order_ts"),
        )
        .withColumn("days_since_last_order",
                    F.datediff(F.current_timestamp(), F.col("last_order_ts"))))

@dlt.table(
    name="gold_top_category_90d",
    comment="Category preference over the last 90 days.",
)
def gold_top_category_90d():
    last_90d = (dlt.read("silver_completed_orders")
        .filter(F.col("order_ts") >= F.current_timestamp()
                                     - F.expr("INTERVAL 90 DAYS")))
    by_cat = last_90d.groupBy("user_id", "category").agg(F.count("*").alias("n"))
    rank_win = Window.partitionBy("user_id").orderBy(F.desc("n"))
    return (by_cat
        .withColumn("rk", F.row_number().over(rank_win))
        .filter(F.col("rk") == 1)
        .select("user_id", F.col("category").alias("top_category_90d")))

@dlt.table(
    name="user_features_gold",
    comment="Per-user features for retail ML. Registered as a feature table.",
    table_properties={"quality": "gold", "consumer": "feature_store"},
)
@dlt.expect_or_fail("user_id_unique",
                    "COUNT(DISTINCT user_id) = COUNT(*)")
def user_features_gold():
    return (dlt.read("gold_user_behavior_recent").alias("r")
        .join(dlt.read("gold_user_behavior_lifetime").alias("l"), "user_id", "outer")
        .join(dlt.read("gold_top_category_90d").alias("c"),       "user_id", "outer")
        .withColumn("feature_ts", F.current_timestamp())
        .na.fill({"orders_30d": 0, "spend_30d": 0.0, "lifetime_spend": 0.0})
        .select(
            "user_id",
            "orders_30d",
            "spend_30d",
            "lifetime_spend",
            "days_since_last_order",
            "top_category_90d",
            "feature_ts",
        ))
