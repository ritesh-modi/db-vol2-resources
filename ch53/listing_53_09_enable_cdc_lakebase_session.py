"""
Chapter 53, Listing 53.9 - Stream Lakebase session tables into UC bronze Delta via Lakeflow Connect PostgreSQL CDC.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: `w.database.enable_cdc(...)` is **not** a real SDK method. For the
**Lakebase -> UC** direction (Postgres CDC into the lakehouse), the
real Databricks pattern is **Lakeflow Connect's PostgreSQL CDC
connector**, deployed as an SDP pipeline. See Chapter 31 §31.7 for the
full pattern; the snippet below shows the per-table SDP shape pointed
at a Lakebase UC connection.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Stream the Lakebase session tables into UC bronze Delta via a Lakeflow
# Connect PostgreSQL CDC pipeline. The CONNECTION below points at the
# Lakebase instance (the same instance exposed through `w.database`),
# and each `@dlt.table` becomes a streaming target backed by Postgres CDC.
import dlt
from pyspark.sql.functions import current_timestamp


# Pre-req (one-time, by an admin):
#   CREATE CONNECTION retail_app_lakebase TYPE POSTGRESQL OPTIONS (
#       host  '<instance.read_write_dns>',
#       port  '5432',
#       database 'retail_app',
#       ... credentials via UC secret ...);
LAKEBASE_CONNECTION = "retail_app_lakebase"

for source_table in ["user_sessions", "carts", "assistant_messages"]:

    @dlt.table(name=f"{source_table}_cdc",
               comment=f"CDC bronze mirror of Lakebase retail_app.{source_table}")
    def _factory(source_table=source_table):    # closure-bind the loop var
        return (spark.readStream
                .format("postgresql_cdc")
                .option("connection", LAKEBASE_CONNECTION)
                .option("source_schema", "retail_app")
                .option("source_table",  source_table)
                .load()
                .withColumn("_ingest_time", current_timestamp())
                )

# Downstream: the analytics team's SDP pipeline reads the bronze CDC
# tables and builds gold aggregates (session duration, cart abandonment
# rate, conversation-to-conversion correlations). The data engineer
# never touches Lakebase directly; they read the Delta mirror.
