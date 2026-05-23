"""
Chapter 53, Listing 53.3 - Connection from a Databricks App's Python code.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: there is no `w.database.get_connection()` method on the SDK. The
real way to obtain authenticated Postgres credentials for a Lakebase
instance is `w.database.generate_database_credential(...)`, which
returns a `DatabaseCredential(token, expiration_time)`. Build the
psycopg connection URL yourself using the instance's `read_write_dns`
endpoint and the token as the password.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Connection from a Databricks App's Python code. The app's SP is
# already authenticated inside the app runtime; ask the SDK for a
# short-lived OAuth token and use it as the Postgres password.

import psycopg, uuid
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

INSTANCE_NAME = "retail-app-lakebase"
DATABASE_NAME = "retail_app"

# 1. Resolve the instance's read/write DNS endpoint.
instance = w.database.get_database_instance(name=INSTANCE_NAME)
host     = instance.read_write_dns

# 2. Ask the SDK for a short-lived database credential (OAuth-derived).
cred = w.database.generate_database_credential(
    instance_names=[INSTANCE_NAME],
    request_id=str(uuid.uuid4()),
)
# cred.token is a JWT-shaped password; cred.expiration_time tells you when to rotate.

# 3. Build the psycopg connection. The username is the caller's identity
#    (workspace user_name for a developer, or SP application_id when
#    running inside a Databricks App).
me = w.current_user.me()
conn = psycopg.connect(
    host=host, port=5432, dbname=DATABASE_NAME,
    user=me.user_name, password=cred.token,
    sslmode="require", autocommit=False,
)

with conn.cursor() as cur:
    cur.execute(
        "INSERT INTO user_sessions (user_id, cart_items, last_updated) "
        "VALUES (%s, %s, now())",
        ("cust_00421", '["sku_10431", "sku_20219"]'),
    )
    conn.commit()
