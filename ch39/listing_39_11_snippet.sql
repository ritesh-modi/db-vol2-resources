-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 39, Listing 39.11 - extracted listing
--
 

# Under the hood, every Tableau chart generates SQL like:

SELECT r.region_name,
       m.month,
       SUM(m.revenue) AS total_revenue
FROM main_prod.retail.mv_revenue_by_region_month m
JOIN main_prod.retail.dim_region                 r
    USING (region_id)
WHERE m.month >= :start_date                      -- Tableau parameter
  AND m.month <  :end_date
GROUP BY r.region_name, m.month
ORDER BY m.month, r.region_name;

# The SQL hits the retail_exec_bi warehouse. The MV returns cached
# aggregates in about 50ms on cache hit, 1-2 seconds on cold scan.
# For a user clicking around, every interaction feels instant.
