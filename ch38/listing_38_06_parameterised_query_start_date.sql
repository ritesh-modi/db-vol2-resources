-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 38, Listing 38.6 - Parameterised query; the :start_date and :region appear as UI inputs.
--
 

-- Parameterised query; the :start_date and :region appear as UI inputs.
SELECT
    r.region_name,
    SUM(o.total_amount) AS revenue
FROM main_prod.retail.gold_orders o
JOIN main_prod.retail.dim_region  r ON o.region_id = r.region_id
WHERE o.order_date >= :start_date             -- date picker
  AND r.region_name IN (:region_list)         -- multi-select dropdown
GROUP BY r.region_name
ORDER BY revenue DESC;

-- When saved to a dashboard, the same two widgets control every
-- chart that reads this query. Change the date, every chart updates.
