-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 53, Listing 53.1 - Grant permissions on a Lakebase-backed UC schema.
--
-- NOTE: Unity Catalog governs a narrower set of privileges on Lakebase-backed
-- schemas than on Delta-backed schemas. The applicable UC privileges are
-- `USE SCHEMA` and `SELECT` only. Write/DDL privileges (`MODIFY`, `CREATE
-- TABLE`, `CREATE FUNCTION`, `EXECUTE`, `REFRESH`, `CREATE VOLUME`, etc.)
-- raise INVALID_PARAMETER_VALUE.PRIVILEGE_NOT_APPLICABLE_TO_ENTITY because
-- they map to Postgres-side operations that are governed by Postgres roles,
-- not by UC. To grant write access on a Lakebase-backed schema, connect to
-- the instance via psycopg/psql with admin credentials and issue Postgres
-- GRANTs (`GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA ... TO ...`)
-- mapped to a Postgres role tied to the UC principal.

-- Read-side grants are governed by UC and audited via system.access.audit.

-- Grant the retail app's service principal read access on the session schema.
GRANT USE SCHEMA, SELECT
ON SCHEMA main_prod.retail_app
TO `retail-app-sp@contoso.onmicrosoft.com`;

-- Grant the Model Serving endpoint's SP read-only on the feature mirror.
GRANT USE SCHEMA, SELECT
ON SCHEMA main_prod.retail_features_online
TO `retail-recommender-endpoint-sp@contoso.onmicrosoft.com`;

-- Grant the analytics group audit-only access.
GRANT USE SCHEMA, SELECT
ON SCHEMA main_prod.retail_app
TO `retail-analytics-group`;

-- These same objects show up in the inference table, lineage graph,
-- and audit log as regular UC objects.
SELECT * FROM system.access.audit
WHERE request_params.name LIKE 'main_prod.retail_app.%'
  AND event_time >= current_timestamp() - INTERVAL 1 DAY;
