"""
Chapter 53, Listing 53.4 - Reverse-ETL via a Lakeflow Job.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: an alternative to the Postgres-write-loop below is
`w.database.create_synced_database_table(synced_table=SyncedDatabaseTable(...))`,
which materializes a Delta-sourced table directly inside Lakebase with
the platform handling change propagation. Use this listing's shape
when you need bespoke MERGE semantics (e.g. the `WHERE
existing.updated_at < EXCLUDED.updated_at` guard below); use the
synced-table API when a straight mirror is enough.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Reverse-ETL via a Lakeflow Job. Runs hourly; takes the latest customer
# segmentation from Delta and upserts it into Lakebase.

import uuid
import psycopg
from pyspark.sql import SparkSession
from databricks.sdk import WorkspaceClient

w     = WorkspaceClient()
spark = SparkSession.getActiveSession()      # injected by Databricks runtime

INSTANCE_NAME = "retail-app-lakebase"
DATABASE_NAME = "retail_app"


def sync_segmentation():
    # 1) Read the latest gold segmentation from Delta.
    rows = spark.sql('''
        SELECT customer_id, segment, ltv_tier, updated_at
        FROM main_prod.retail.gold_customer_segmentation
        WHERE updated_at >= current_timestamp() - INTERVAL 2 HOURS
    ''').collect()

    # 2) Open a Lakebase connection using a fresh OAuth credential.
    instance = w.database.get_database_instance(name=INSTANCE_NAME)
    cred     = w.database.generate_database_credential(
        instance_names=[INSTANCE_NAME],
        request_id=str(uuid.uuid4()),
    )

    me = w.current_user.me()
    with psycopg.connect(host=instance.read_write_dns, port=5432,
                         dbname=DATABASE_NAME,
                         user=me.user_name, password=cred.token,
                         sslmode="require", autocommit=False) as conn:
        with conn.cursor() as cur:
            for row in rows:
                # 3) Upsert into Lakebase. INSERT ... ON CONFLICT is Postgres-native.
                cur.execute('''
                    INSERT INTO customer_segments
                        (customer_id, segment, ltv_tier, updated_at)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (customer_id) DO UPDATE SET
                        segment    = EXCLUDED.segment,
                        ltv_tier   = EXCLUDED.ltv_tier,
                        updated_at = EXCLUDED.updated_at
                    WHERE customer_segments.updated_at < EXCLUDED.updated_at
                ''', (row.customer_id, row.segment, row.ltv_tier, row.updated_at))
        conn.commit()


sync_segmentation()
