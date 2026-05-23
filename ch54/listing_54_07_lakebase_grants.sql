-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 54, Listing 54.7 - Lakebase grants: two schemas, separate permissions.
--
-- Run from a DBSQL editor or via `databricks sql execute-statement`.
-- The principals referenced below are Azure AD / Entra service principals;
-- substitute your own workspace's SP UPNs.

-- retail_features_online: read-only by the recommender endpoint;
--                         written to only by the Feature Engineering publisher.
-- retail_app:             read-write by the storefront app's SP.

GRANT USE SCHEMA, SELECT
ON SCHEMA main_prod.retail_features_online
TO `retail-recommender-endpoint-sp@contoso.onmicrosoft.com`;

GRANT USE SCHEMA, CREATE TABLE, MODIFY, SELECT
ON SCHEMA main_prod.retail_app
TO `retail-app-sp@contoso.onmicrosoft.com`;

-- Analytics reads everything through CDC-backed bronze Delta, never
-- direct from Lakebase (Section 53.8 anti-pattern).
GRANT USE SCHEMA, SELECT
ON SCHEMA main_prod.retail_app_bronze
TO `retail-analytics-group`;
