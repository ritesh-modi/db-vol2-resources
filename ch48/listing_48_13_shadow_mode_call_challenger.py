"""
Chapter 48, Listing 48.13 - Shadow mode: call the challenger on every request; log its response;

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk

NOTE: this listing provisions or calls managed cloud resources
(endpoints, monitors, feature tables, vector indexes, or similar).
Expect cost for anything long-lived; clean up after use.
"""

from _runtime import spark  # injected by Databricks in production

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses

# Shadow mode: call the challenger on every request; log its response;
# return only the champion's response to the user.
#
# This is implemented in the application layer, not the endpoint config.
# Model Serving endpoints do not natively fan out, so the caller issues
# both calls and discards the challenger output from the response path.

import concurrent.futures
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

def recommend_with_shadow(user_id: str, recent_views: list[str]) -> dict:
    '''Return the champion's recommendation; log challenger's in parallel.'''
    payload = [{"user_id": user_id, "recent_views": recent_views}]

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        fut_champ = pool.submit(
            w.serving_endpoints.query,
            name="retail-recommender",
            dataframe_records=payload,
        )
        fut_shadow = pool.submit(
            w.serving_endpoints.query,
            name="retail-recommender-shadow",
            dataframe_records=payload,
        )

    champ = fut_champ.result().predictions[0]

    try:
        shadow = fut_shadow.result(timeout=0.5)
        log_shadow_prediction(
            user_id=user_id,
            champion_picks=champ,
            shadow_picks=shadow.predictions[0],
        )
    except Exception:
        pass   # shadow failures must never affect the user; log and move on

    return {"picks": champ}


def log_shadow_prediction(user_id, champion_picks, shadow_picks):
    '''Land the comparison in a UC table for offline analysis.'''
    from pyspark.sql import functions as F
    spark.createDataFrame([{
        "user_id":        user_id,
        "champion_picks": champion_picks,
        "shadow_picks":   shadow_picks,
        "disagree_count": len(set(champion_picks) ^ set(shadow_picks)),
        "event_ts":       F.current_timestamp(),
    }]).write.mode("append").saveAsTable("main_prod.retail_ops.shadow_predictions")
