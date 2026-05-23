"""
Chapter 53, Listing 53.2 - Create a Lakebase instance.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: `DatabaseInstanceCapacity` is **not** a real enum in the SDK; the
`DatabaseInstance.capacity` field is a plain string (e.g. "CU_1",
"CU_2", "CU_4", "CU_8"). Similarly, there is no `serverless_config`
field on `DatabaseInstance` — autoscaling and idle-timeout behavior are
governed by the workspace-level Lakebase usage policy referenced via
`usage_policy_id`, not by an inline serverless block. The chapter
previously taught both fields; they're fictional.

The corrected call uses the real `DatabaseInstance` fields: `name`,
`capacity`, `stopped`, `node_count`, `pg_version`,
`enable_pg_native_login`, `enable_readable_secondaries`,
`retention_window_in_days`, `usage_policy_id`, `parent_instance_ref`,
`custom_tags`.

TIER B: provisions managed cloud resources; Lakebase instances bill
hourly. Clean up with `w.database.delete_database_instance(name=...,
purge=True)` when done.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Create a Lakebase instance. One-time setup per workspace or per
# business unit. The instance is the compute + storage unit; it holds
# many databases and schemas.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.database import DatabaseInstance, DatabaseCatalog

w = WorkspaceClient()

instance = w.database.create_database_instance(
    database_instance=DatabaseInstance(
        name="retail-app-lakebase",
        capacity="CU_4",                       # plain string; the SDK has no enum
        stopped=False,
        node_count=1,
        # Idle scale-to-zero and other serverless behaviour are configured
        # through the workspace-level Lakebase usage policy
        # (`usage_policy_id`), set once by an admin. No inline block.
    ),
)

# Wait for the instance to be AVAILABLE (typically 1-3 minutes), then
# create a database inside it. Every Lakebase instance starts with a
# `databricks_postgres` default database; create named databases for
# isolation.
w.database.wait_get_database_instance_database_available(name="retail-app-lakebase")

w.database.create_database_catalog(
    catalog=DatabaseCatalog(
        name="retail_app",                     # UC catalog name
        database_instance_name="retail-app-lakebase",
        database_name="retail_app",            # Postgres database name inside the instance
        create_database_if_not_exists=True,
    ),
)
