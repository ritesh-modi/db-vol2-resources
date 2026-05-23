-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 46, Listing 46.21 - The last 20 alias moves on any registry model in the prod catalog.
--
 

-- The last 20 alias moves on any registry model in the prod catalog.
-- Answers "who promoted what, when?" without any custom tooling.

SELECT
    event_time,
    user_identity.email          AS actor,
    action_name,                  -- 'setRegisteredModelAlias', ...
    request_params.name           AS model_name,
    request_params.alias          AS alias,
    request_params.version        AS version
FROM system.access.audit
WHERE service_name = 'unityCatalog'
  AND action_name IN (
      'setRegisteredModelAlias',
      'deleteRegisteredModelAlias',
      'createModelVersion',
      'deleteModelVersion'
  )
  AND request_params.name LIKE 'main_prod.retail.%'
  AND event_time >= current_timestamp() - INTERVAL 7 DAYS
ORDER BY event_time DESC
LIMIT 20;
