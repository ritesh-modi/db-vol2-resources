"""
Chapter 43, Listing 43.10 - Authenticate a production workload with OAuth M2M.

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


# Authenticate a production workload with OAuth M2M.
# The client secret lives in Azure Key Vault, never in code.

import os
from databricks.sdk import WorkspaceClient
from databricks.sdk.core import Config

cfg = Config(
    host            = os.environ["DATABRICKS_HOST"],
    client_id       = os.environ["DATABRICKS_CLIENT_ID"],      # SP application ID
    client_secret   = os.environ["DATABRICKS_CLIENT_SECRET"],  # from Key Vault
    auth_type       = "oauth-m2m",
)

w = WorkspaceClient(config=cfg)
resp = w.serving_endpoints.query(
    name="retail-recommender",
    dataframe_records=[{"customer_id": "cust_00421"}],
)
print(resp.predictions)

# The SDK caches the access token and refreshes it when it expires,
# so you never see the refresh in your code.
