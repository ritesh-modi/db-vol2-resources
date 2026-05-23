"""
Chapter 53, Listing 53.5 - Sync a Lakebase table into Unity Catalog via a synced table.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: there is no `w.database.enable_cdc(...)` method on the SDK. The
real Databricks pattern for moving rows between Lakebase and Unity
Catalog has two flavours, and you pick by direction:

  * **UC Delta -> Lakebase** (the more common case): use
    `w.database.create_synced_database_table(synced_table=...)`. The
    platform materializes the Delta table inside Lakebase, keeps it in
    sync via a managed pipeline, and exposes the UC view that points at
    the Lakebase copy.

  * **Lakebase -> UC bronze Delta** (Postgres-CDC-into-the-lakehouse):
    use **Lakeflow Connect's PostgreSQL CDC connector** (Chapter 31),
    which is a separate API (`pipelines.create` with
    `format("postgresql_cdc")`). There is no SDK method that takes
    `source_schema/source_table/target_catalog/target_schema/target_table`
    in one call.

This listing shows the synced-table path (UC -> Lakebase). For the
Lakebase -> UC direction, refer to Chapter 31 §31.7.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Sync a Unity Catalog Delta table into Lakebase via the synced-table
# API. The platform reads Delta and materializes the rows into a
# Lakebase-backed table that's queryable from both sides.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.database import (
    SyncedDatabaseTable, SyncedTableSpec, SyncedTableSchedulingPolicy,
    NewPipelineSpec,
)

w = WorkspaceClient()

w.database.create_synced_database_table(
    synced_table=SyncedDatabaseTable(
        name="main_prod.retail_app.user_sessions_synced",   # UC three-part name
        database_instance_name="retail-app-lakebase",
        logical_database_name="retail_app",
        spec=SyncedTableSpec(
            source_table_full_name="main_prod.retail.user_sessions_gold",
            primary_key_columns=["session_id"],
            create_database_objects_if_missing=True,
            scheduling_policy=SyncedTableSchedulingPolicy.CONTINUOUS,
            new_pipeline_spec=NewPipelineSpec(
                storage_catalog="main_prod",
                storage_schema="retail_app",
            ),
        ),
    ),
)

# The synced table is queryable from Lakebase as
# retail_app.user_sessions_synced and from UC as
# main_prod.retail_app.user_sessions_synced. Both sides see the same
# rows, kept in sync continuously.
