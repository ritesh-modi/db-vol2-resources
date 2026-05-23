-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 39, Listing 39.13 - extracted listing
--
 

# Schedule a refresh:
#
#   Tableau Server > Workbook > Schedules > Add
#   Frequency: every 15 minutes
#   Start time: 07:00 Europe/London
#   Run under: (inherits the embedded SP credential above)
#
# Verify via Query History on the Databricks side:
SELECT
    statement_text,
    executed_by,
    start_time,
    total_duration_ms / 1000 AS seconds,
    read_cache_hit
FROM system.query.history
WHERE executed_by = 'sp-retail-tableau-prod@<tenant>.onmicrosoft.com'
  AND start_time >= CURRENT_TIMESTAMP() - INTERVAL 1 HOUR
ORDER BY start_time DESC;

# Expected: rows showing Tableau's auto-refresh SQL, sub-second
# duration on cache hits, 1-2 second duration on cold runs.
