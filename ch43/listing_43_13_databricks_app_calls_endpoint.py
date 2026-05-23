"""
Chapter 43, Listing 43.13 - The Databricks App calls the endpoint on every page render.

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


# The Databricks App calls the endpoint on every page render.
# Authenticated through the app's service principal with OAuth M2M.

from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

def recommend(customer_id: str, recent_views: list[str]) -> list[str]:
    resp = w.serving_endpoints.query(
        name="retail-recommender",
        dataframe_records=[{
            "customer_id":  customer_id,
            "recent_views": recent_views,
        }],
    )
    return resp.predictions[0]         # list of 10 SKUs

# On a page render, the storefront does:
picks = recommend("cust_00421", ["sku_10431","sku_20219","sku_20421"])
# ['sku_30771','sku_30912','sku_20421','sku_30411','sku_40221', ...]
