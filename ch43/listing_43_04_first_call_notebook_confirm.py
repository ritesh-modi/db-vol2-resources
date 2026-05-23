"""
Chapter 43, Listing 43.4 - First call from a notebook to confirm the endpoint is alive and the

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

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# First call from a notebook to confirm the endpoint is alive and the
# response shape matches the model signature.
import os, json, requests

HOST  = os.environ["DATABRICKS_HOST"]
TOKEN = os.environ["DATABRICKS_TOKEN"]   # an OAuth M2M access token is preferred

url = f"{HOST}/serving-endpoints/retail-recommender/invocations"
headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

payload = {
    "dataframe_records": [
        {
            "customer_id":  "cust_00421",
            "recent_views": ["sku_10431", "sku_20219", "sku_20421"],
        }
    ]
}

resp = requests.post(url, headers=headers, data=json.dumps(payload), timeout=5)
resp.raise_for_status()
print(resp.json())
# {"predictions": [["sku_30771","sku_30912","sku_20421", ... ten items ...]]}
