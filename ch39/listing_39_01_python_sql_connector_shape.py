"""
Chapter 39, Listing 39.1 - Python SQL Connector: the shape every driver follows.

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


# Python SQL Connector: the shape every driver follows.
import os
from databricks import sql
from databricks.sdk.core import Config, oauth_service_principal

SERVER_HOSTNAME = "adb-1234567890.azuredatabricks.net"          # workspace host
HTTP_PATH       = "/sql/1.0/warehouses/abc123def456"            # the warehouse

def credentials_provider():
    # OAuth M2M against the workspace (Chapter 27 Section 27.3 sets these up).
    # The real symbol lives in databricks.sdk.core, not databricks.sql.
    config = Config(
        host          = f"https://{SERVER_HOSTNAME}",
        client_id     = os.environ["DATABRICKS_CLIENT_ID"],
        client_secret = os.environ["DATABRICKS_CLIENT_SECRET"],
    )
    return oauth_service_principal(config)

with sql.connect(
    server_hostname      = SERVER_HOSTNAME,
    http_path            = HTTP_PATH,
    credentials_provider = credentials_provider,
) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT region_name, SUM(revenue) "
                    "FROM main_prod.retail.mv_revenue_by_region_month "
                    "WHERE month = CURRENT_DATE() - INTERVAL 1 MONTH "
                    "GROUP BY region_name")
        for row in cur.fetchall():
            print(row)
