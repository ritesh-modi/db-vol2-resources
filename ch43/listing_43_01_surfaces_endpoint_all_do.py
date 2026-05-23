"""
Chapter 43, Listing 43.1 - Three surfaces, one endpoint. All three do the same POST.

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


# Three surfaces, one endpoint. All three do the same POST.

# 1) cURL: the rawest surface, good for ad-hoc debugging.
# curl -X POST \
#   "$DATABRICKS_HOST/serving-endpoints/retail-recommender/invocations" \
#   -H "Authorization: Bearer $DATABRICKS_TOKEN" \
#   -H "Content-Type: application/json" \
#   -d '{"dataframe_records": [{"customer_id": "cust_00421"}]}'

# 2) Databricks Python SDK: the native Python surface.
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()
resp = w.serving_endpoints.query(
    name="retail-recommender",
    dataframe_records=[{"customer_id": "cust_00421"}],
)
print(resp.predictions)

# 3) AI SQL: calling the same endpoint from a SELECT.
# SELECT ai_query(
#     endpoint => 'retail-recommender',
#     request  => named_struct('customer_id', 'cust_00421')
# ) FROM dual;
