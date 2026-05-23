-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 48, Listing 48.9 - The query every incident starts with. Traces the current @prod
--
 

-- The query every incident starts with. Traces the current @prod
-- version back to the alias move that put it there, the user who made
-- the move, and the training run that produced the version.

WITH alias_moves AS (
    SELECT
        event_time,
        user_identity.email          AS actor,
        request_params.name           AS model_name,
        request_params.alias          AS alias,
        request_params.version        AS version
    FROM system.access.audit
    WHERE service_name = 'unityCatalog'
      AND action_name = 'setRegisteredModelAlias'
      AND request_params.name = 'main_prod.retail.recommender_model'
      AND request_params.alias = 'prod'
      AND event_time >= current_timestamp() - INTERVAL 30 DAYS
),
latest AS (
    SELECT *,
           row_number() OVER (ORDER BY event_time DESC) AS rn
    FROM alias_moves
)
SELECT *
FROM latest
WHERE rn <= 5;

-- In Python, resolve each result row into the actual training run.
