-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 47, Listing 47.13 - Which jobs have read from user_features in the last 30 days?
--
 

-- Which jobs have read from user_features in the last 30 days?
-- Output includes training runs, batch scoring jobs, and endpoint reads.

SELECT
    source_table_full_name,
    entity_type,              -- 'notebook', 'pipeline', 'serving_endpoint'
    entity_id,
    entity_run_id,
    event_date,
    count(*) AS reads
FROM system.access.table_lineage
WHERE source_table_full_name = 'main_prod.retail.user_features'
  AND event_date >= current_date() - INTERVAL 30 DAYS
GROUP BY 1, 2, 3, 4, 5
ORDER BY reads DESC;

-- And upstream: what tables does user_features depend on?
SELECT DISTINCT
    target_table_full_name,
    source_table_full_name,
    source_type
FROM system.access.table_lineage
WHERE target_table_full_name = 'main_prod.retail.user_features_gold'
  AND event_date >= current_date() - INTERVAL 30 DAYS;
