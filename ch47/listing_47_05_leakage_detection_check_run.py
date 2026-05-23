"""
Chapter 47, Listing 47.5 - A leakage-detection check. Run it after every training-set build.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER A: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk
"""

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# A leakage-detection check. Run it after every training-set build.
# Fails loudly if any feature row was pulled from the future.

from pyspark.sql import functions as F

# The training set exposes the joined DataFrame plus the original feature
# rows it used. Instrument the join to record feature_ts alongside the
# features, then assert feature_ts <= event_ts.
joined = (training_df
    .join(spark.table("main_prod.retail.user_features"),
          on=["user_id"], how="left")
    .filter(F.col("feature_ts") > F.col("event_ts"))
)

bad_rows = joined.count()
if bad_rows:
    raise RuntimeError(
        f"Leakage: {bad_rows} training rows used feature values from the future."
    )
print("Point-in-time correctness: passed.")

# A second check: summary statistics should not be suspicious.
# If val metrics improve 10 points when point-in-time is turned off,
# leakage is the likely cause; audit the pipeline.
