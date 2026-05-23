-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 47, Listing 47.14 - The standard permission grid for a production feature table.
--
-- IMPORTANT: On Entra-backed Azure Databricks workspaces, GRANT statements
-- must reference principals by their Entra **application_id GUID** for
-- service principals (and group_id GUID for groups), NOT the display-name
-- `<name>@<tenant>.onmicrosoft.com`. The chapter's original draft used
-- display names; every statement failed with
--   [PRINCIPAL_DOES_NOT_EXIST] Could not find principal with name ...
-- The :sp_<role>_id placeholders below should be replaced with the
-- actual application_id GUIDs from your workspace's service-principal
-- list (`databricks service-principals list`).

-- Owner: platform MLOps SP. Can manage, drop, re-shape.
ALTER TABLE main_prod.retail.user_features
    OWNER TO `:sp_platform_id`;

-- Producer: the SDP pipeline's SP. Writes the feature rows.
GRANT MODIFY ON TABLE main_prod.retail.user_features
    TO `:sp_features_pipeline_id`;

-- Consumers: training jobs, endpoint SPs, dashboards. SELECT only.
GRANT SELECT ON TABLE main_prod.retail.user_features
    TO `:sp_training_id`;
GRANT SELECT ON TABLE main_prod.retail.user_features
    TO `:sp_endpoint_id`;
GRANT SELECT ON TABLE main_prod.retail.user_features
    TO `:sp_dashboards_id`;

-- Schema-level browse so new team members can discover the table.
-- Groups are referenced by group_id GUID, not display name.
GRANT USE SCHEMA ON SCHEMA main_prod.retail
    TO `:engineers_group_id`;
