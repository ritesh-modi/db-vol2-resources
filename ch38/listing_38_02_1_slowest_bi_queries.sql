-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 38, Listing 38.2 - 1. Slowest BI queries, last 7 days, on the retail warehouse.
--
 

-- 1. Slowest BI queries, last 7 days, on the retail warehouse.
SELECT
    statement_text,
    executed_by,
    AVG(total_duration_ms) / 1000           AS avg_sec,
    COUNT(*)                                AS run_count,
    SUM(CASE WHEN read_cache_hit THEN 1 ELSE 0 END) AS cache_hits
FROM system.query.history
WHERE warehouse_id = '01ab234cd5678901'              -- the retail BI warehouse
  AND start_time >= CURRENT_TIMESTAMP() - INTERVAL 7 DAYS
  AND status = 'FINISHED'
GROUP BY statement_text, executed_by
HAVING AVG(total_duration_ms) > 5000                 -- over 5s median
ORDER BY avg_sec DESC
LIMIT 20;

-- 2. Queries that SHOULD have cached but did not.
--    A repeated query text that never cache-hits means non-determinism in SQL.
SELECT
    statement_text,
    COUNT(*)                                AS runs,
    SUM(CASE WHEN read_cache_hit THEN 1 ELSE 0 END) AS cache_hits,
    (1 - SUM(CASE WHEN read_cache_hit THEN 1 ELSE 0 END) / COUNT(*)) AS miss_rate
FROM system.query.history
WHERE warehouse_id = '01ab234cd5678901'
  AND start_time >= CURRENT_TIMESTAMP() - INTERVAL 7 DAYS
  AND status = 'FINISHED'
GROUP BY statement_text
HAVING COUNT(*) >= 10 AND miss_rate > 0.5
ORDER BY runs DESC
LIMIT 20;

-- 3. Who is running the most expensive queries (bytes-read proxy for cost).
SELECT
    executed_by,
    COUNT(*)                AS queries,
    SUM(read_bytes) / 1e12  AS tb_read,
    AVG(total_duration_ms) / 1000 AS avg_sec
FROM system.query.history
WHERE warehouse_id = '01ab234cd5678901'
  AND start_time >= CURRENT_TIMESTAMP() - INTERVAL 7 DAYS
GROUP BY executed_by
ORDER BY tb_read DESC
LIMIT 10;
