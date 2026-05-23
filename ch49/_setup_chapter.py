"""Chapter bootstrap: creates catalogs, schemas, and optional sample tables.

Called by every Tier A/B listing in this chapter. Idempotent: safe to
run multiple times; skips objects that already exist.

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...

On a fresh Databricks workspace, the principal running these listings
needs CREATE CATALOG (or an existing catalog with CREATE SCHEMA) and
CREATE TABLE on the schemas used below. The `samples` catalog is
pre-populated and requires no setup.

This module is auto-generated per chapter; edit the hand-written helpers
in `_sample_data.py` (next to this file) to change the sample rows.
"""
import re
import time

from _runtime import spark


def ensure_catalog(name: str) -> None:
    # Existence check first: on accounts with account-level Default
    # Storage, the SQL CREATE fails BEFORE the IF NOT EXISTS clause
    # short-circuits, even when the catalog already exists.
    existing = {row.catalog for row in spark.sql("SHOW CATALOGS").collect()}
    if name not in existing:
        spark.sql(f"CREATE CATALOG IF NOT EXISTS `{name}`")
def ensure_schema(catalog: str, schema: str) -> None:
    ensure_catalog(catalog)
    spark.sql(f"CREATE SCHEMA IF NOT EXISTS `{catalog}`.`{schema}`")


def ensure_catalog_schema(fqn: str) -> None:
    """Accept `catalog.schema.table`, create catalog + schema if missing."""
    parts = fqn.split(".")
    if len(parts) >= 2:
        ensure_schema(parts[0], parts[1])


# --------------------- Sample-data helpers ------------------------------
#
# Create a minimal-but-realistic Delta table that matches the schema the
# chapter prose assumes. Each helper is idempotent. Pass the fully
# qualified name you want the table to live at.

def ensure_orders(fqn: str, n: int = 200) -> None:
    ensure_catalog_schema(fqn)
    exists = _table_exists(fqn)
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {fqn} (
            order_id STRING,
            customer_id STRING,
            product_id STRING,
            region_id STRING,
            channel STRING,
            order_date DATE,
            order_ts TIMESTAMP,
            quantity INT,
            unit_price DOUBLE,
            total_amount DOUBLE,
            status STRING
        ) USING DELTA
    """)
    if not exists or spark.table(fqn).count() == 0:
        spark.sql(f"""
            INSERT INTO {fqn}
            SELECT
                concat('o', cast(id as string)) as order_id,
                concat('c', cast(id % 40 as string)) as customer_id,
                concat('p', cast(id % 25 as string)) as product_id,
                concat('r', cast(id % 5 as string))  as region_id,
                case when id % 3 = 0 then 'web' when id % 3 = 1 then 'app' else 'store' end,
                date_add(current_date(), INT(-(id % 90))),
                current_timestamp() - make_interval(0,0,0,id % 90,0,0,0),
                (id % 5) + 1,
                100.0 + (id % 50) * 10.0,
                ((id % 5) + 1) * (100.0 + (id % 50) * 10.0),
                case when id % 10 = 0 then 'cancelled' else 'completed' end
            FROM range({n})
        """)


def ensure_customers(fqn: str, n: int = 100) -> None:
    ensure_catalog_schema(fqn)
    exists = _table_exists(fqn)
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {fqn} (
            customer_id STRING,
            name STRING,
            email STRING,
            country STRING,
            signup_date DATE,
            lifetime_spend DOUBLE
        ) USING DELTA
    """)
    if not exists or spark.table(fqn).count() == 0:
        spark.sql(f"""
            INSERT INTO {fqn}
            SELECT
                concat('c', cast(id as string)),
                concat('Customer ', cast(id as string)),
                concat('user', cast(id as string), '@example.com'),
                case when id % 3 = 0 then 'IN' when id % 3 = 1 then 'US' else 'GB' end,
                date_add(current_date(), INT(-(id % 720))),
                1000.0 + (id % 100) * 50.0
            FROM range({n})
        """)


def ensure_products(fqn: str, n: int = 50) -> None:
    ensure_catalog_schema(fqn)
    exists = _table_exists(fqn)
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {fqn} (
            product_id STRING,
            product_name STRING,
            category STRING,
            list_price DOUBLE,
            active BOOLEAN
        ) USING DELTA
    """)
    if not exists or spark.table(fqn).count() == 0:
        spark.sql(f"""
            INSERT INTO {fqn}
            SELECT
                concat('p', cast(id as string)),
                concat('Product ', cast(id as string)),
                case when id % 4 = 0 then 'Electronics'
                     when id % 4 = 1 then 'Apparel'
                     when id % 4 = 2 then 'Home'
                     else 'Books' end,
                50.0 + (id % 20) * 25.0,
                id % 15 != 0
            FROM range({n})
        """)


def ensure_reviews(fqn: str, n: int = 80) -> None:
    ensure_catalog_schema(fqn)
    exists = _table_exists(fqn)
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {fqn} (
            review_id STRING,
            customer_id STRING,
            product_id STRING,
            review_date DATE,
            review_text STRING,
            rating INT,
            source_channel STRING
        ) USING DELTA
    """)
    if not exists or spark.table(fqn).count() == 0:
        spark.sql(f"""
            INSERT INTO {fqn}
            SELECT
                concat('rv', cast(id as string)),
                concat('c', cast(id % 40 as string)),
                concat('p', cast(id % 25 as string)),
                date_add(current_date(), INT(-(id % 60))),
                case when id % 3 = 0 then 'Excellent product, arrived on time. Highly recommend.'
                     when id % 3 = 1 then 'Product broke within a week. Very disappointed.'
                     else 'Average. Does the job but nothing special.' end,
                (id % 5) + 1,
                case when id % 2 = 0 then 'web' else 'app' end
            FROM range({n})
        """)


def ensure_events(fqn: str, n: int = 500) -> None:
    ensure_catalog_schema(fqn)
    exists = _table_exists(fqn)
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {fqn} (
            event_id STRING,
            user_id STRING,
            session_id STRING,
            event_ts TIMESTAMP,
            event_type STRING,
            product_id STRING,
            price_inr DOUBLE
        ) USING DELTA
    """)
    if not exists or spark.table(fqn).count() == 0:
        spark.sql(f"""
            INSERT INTO {fqn}
            SELECT
                concat('e', cast(id as string)),
                concat('u', cast(id % 50 as string)),
                uuid(),
                current_timestamp() - make_interval(0,0,0,0,0,id,0),
                case when id % 3 = 0 then 'view' when id % 3 = 1 then 'click' else 'purchase' end,
                concat('p', cast(id % 25 as string)),
                (100.0 + (id % 20) * 50.0) * 83.0
            FROM range({n})
        """)


def ensure_regions(fqn: str) -> None:
    ensure_catalog_schema(fqn)
    exists = _table_exists(fqn)
    spark.sql(f"""
        CREATE TABLE IF NOT EXISTS {fqn} (
            region_id STRING,
            region_name STRING,
            country STRING
        ) USING DELTA
    """)
    if not exists or spark.table(fqn).count() == 0:
        spark.sql(f"""
            INSERT INTO {fqn} VALUES
                ('r0','North','IN'),
                ('r1','South','IN'),
                ('r2','West','IN'),
                ('r3','East','IN'),
                ('r4','Central','US')
        """)


def _table_exists(fqn: str) -> bool:
    try:
        spark.table(fqn)
        return True
    except Exception:
        return False


# Map a table name (last segment of fqn) to the best-matching helper.
# Used by the auto-generated `bootstrap()` to populate referenced tables.
_HELPER_MAP = [
    (re.compile(r"orders?$|order_.*|_orders?$|silver_orders|gold_orders|bronze_orders|orders_clean|orders_enriched"), ensure_orders),
    (re.compile(r"customers?$|dim_customer|silver_customers|gold_customers"), ensure_customers),
    (re.compile(r"products?$|dim_product|product_catalog"), ensure_products),
    (re.compile(r"reviews?$|gold_reviews|silver_reviews|bronze_reviews|reviews_enriched"), ensure_reviews),
    (re.compile(r"events?$|click_events|bronze_events|silver_events|gold_events"), ensure_events),
    (re.compile(r"regions?$|dim_region"), ensure_regions),
]


def _helper_for(fqn: str):
    table = fqn.split(".")[-1].lower()
    for pat, fn in _HELPER_MAP:
        if pat.search(table):
            return fn
    return None




# --- chapter-specific bootstrap -----------------------------------------

_CHAPTER_CATALOGS = ['main_prod', 'performance', 'retail_recommender_ops', 'workflow']
_CHAPTER_SCHEMAS  = ['main_prod.retail', 'main_prod.retail_ops', 'performance.precision_at_k', 'retail_recommender_ops.lvdash', 'workflow.parameters']          # list of "catalog.schema" pairs
_CHAPTER_TABLES   = ['main_prod.retail.product_catalog', 'main_prod.retail.user_features', 'main_prod.retail_ops.product_catalog_baseline', 'main_prod.retail_ops.recommender_inference_baseline', 'main_prod.retail_ops.recommender_inference_payload', 'main_prod.retail_ops.recommender_inference_profile_metrics', 'main_prod.retail_ops.user_features_baseline', 'main_prod.retail_ops.user_features_drift_metrics', 'main_prod.retail_ops.user_features_profile_metrics', 'performance.precision_at_k.k_5', 'retail_recommender_ops.lvdash.json', 'workflow.parameters.alert_id', 'workflow.parameters.drift_column', 'workflow.parameters.drift_severity']           # list of fully qualified table names


def bootstrap() -> None:
    """Create every catalog, schema, and sample table referenced by
    Chapter 49 listings. Idempotent."""
    for c in _CHAPTER_CATALOGS:
        ensure_catalog(c)
    for s in _CHAPTER_SCHEMAS:
        cat, sch = s.split(".", 1)
        ensure_schema(cat, sch)
    for fqn in _CHAPTER_TABLES:
        helper = _helper_for(fqn)
        if helper is not None:
            helper(fqn)
        else:
            # Skip stub creation: stubbing write targets caused
            # DELTA_METADATA_MISMATCH errors. Listings that legitimately
            # need a sample table use a specific ensure_* helper.
            ensure_catalog_schema(fqn)
if __name__ == "__main__":
    bootstrap()
    print("Chapter 49 bootstrap complete.")
