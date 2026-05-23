"""
Chapter 47, Listing 47.10 - Serving-side: the caller sends only the keys. Feature hydration is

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

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Serving-side: the caller sends only the keys. Feature hydration is
# handled by the endpoint using the feature spec logged at training time.

from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

resp = w.serving_endpoints.query(
    name="retail-recommender",
    dataframe_records=[
        {"user_id": "cust_00421", "product_id": "sku_10431"},
        {"user_id": "cust_00421", "product_id": "sku_20219"},
    ],
)
print(resp.predictions)
# [[0.88], [0.52]]
#
# What the endpoint did internally on each row:
#   1. Read user_id 'cust_00421' from the online user_features mirror.
#      -> orders_30d=5, spend_30d=7100, days_since_last=3, top_cat=audio
#   2. Read product_id 'sku_10431' from the online product_features mirror.
#      -> product_price=2499, days_since_stocked=14
#   3. Assembled the feature vector + the keys.
#   4. Called the XGBoost predict method.
#   5. Returned the score.
# Total time at the endpoint: a few ms. The caller did not know features
# were even involved.
