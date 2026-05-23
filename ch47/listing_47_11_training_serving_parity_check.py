"""
Chapter 47, Listing 47.11 - Training-serving parity check.

The chapter's original draft called `fe.read_online_features(...)` —
that method does not exist on the shipped `FeatureEngineeringClient`
(`AttributeError: 'FeatureEngineeringClient' object has no attribute
'read_online_features'`). The real path to read the online mirror is
a direct Postgres connection to the Lakebase database the
`fe.publish_table(...)` call provisioned, using the standard `psycopg`
driver with the SP credentials Lakebase uses for auth.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first.

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-feature-engineering databricks-sdk pyspark psycopg[binary]
"""

from _runtime import spark
from _setup_chapter import bootstrap
bootstrap()

import math, os
import psycopg
from pyspark.sql import functions as F

FEATURE_TABLE   = "main_prod.retail.user_features"
LAKEBASE_DB     = "retail_online"
LAKEBASE_TABLE  = "main_prod__retail__user_features"   # mirror table name convention
SAMPLE_SIZE     = 200
FEATURES        = ["orders_30d", "spend_30d", "days_since_last_order"]
TOLERANCE       = 1e-4


def offline_read(user_ids: list[str]) -> dict:
    """Read features through the offline batch path (Delta)."""
    df = (spark.table(FEATURE_TABLE)
              .filter(F.col("user_id").isin(user_ids))
              .toPandas())
    return {r["user_id"]: {f: r[f] for f in FEATURES}
            for _, r in df.iterrows()}


def online_read(conn: psycopg.Connection, user_id: str) -> dict:
    """Read features through the online (Lakebase / Postgres) mirror."""
    cols = ", ".join(FEATURES)
    with conn.cursor() as cur:
        cur.execute(
            f"SELECT {cols} FROM {LAKEBASE_TABLE} WHERE user_id = %s "
            f"ORDER BY feature_ts DESC LIMIT 1",
            (user_id,),
        )
        row = cur.fetchone()
    if not row:
        return {}
    return dict(zip(FEATURES, row))


# 1) Sample a handful of recent users.
user_ids = [r["user_id"] for r in spark.sql(f"""
    SELECT user_id FROM {FEATURE_TABLE}
    ORDER BY feature_ts DESC LIMIT {SAMPLE_SIZE}
""").collect()]

# 2) Read both paths.
offline = offline_read(user_ids)
conn = psycopg.connect(
    host=os.environ["LAKEBASE_HOST"],
    dbname=LAKEBASE_DB,
    user=os.environ["LAKEBASE_USER"],
    password=os.environ["LAKEBASE_PASSWORD"],
    sslmode="require",
)

# 3) Compare row by row.
mismatches = []
for uid in user_ids:
    on  = online_read(conn, uid)
    off = offline.get(uid, {})
    for feat in FEATURES:
        v_on  = on.get(feat)
        v_off = off.get(feat)
        if v_on is None or v_off is None:
            mismatches.append((uid, feat, v_off, v_on, "null"))
            continue
        if isinstance(v_off, float):
            if not math.isclose(v_on, v_off, abs_tol=TOLERANCE):
                mismatches.append((uid, feat, v_off, v_on, "float_diff"))
        elif v_on != v_off:
            mismatches.append((uid, feat, v_off, v_on, "value_diff"))

conn.close()

if mismatches:
    for row in mismatches[:10]:
        print(row)
    raise RuntimeError(
        f"Training-serving parity failed: {len(mismatches)} mismatches "
        f"out of {SAMPLE_SIZE * len(FEATURES)} reads."
    )
print(f"Parity OK on {SAMPLE_SIZE} users x {len(FEATURES)} features.")
