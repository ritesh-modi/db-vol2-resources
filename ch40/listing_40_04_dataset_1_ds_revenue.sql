-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 40, Listing 40.4 - Dataset 1: ds_revenue_by_region_month
--
 

-- Dataset 1: ds_revenue_by_region_month
--   Backs the KPI tile, the revenue-by-region bar, the revenue-trend line.
SELECT r.region_name, m.month, SUM(m.revenue) AS revenue,
       COUNT(DISTINCT m.order_id) AS orders
FROM main_prod.retail.mv_revenue_by_region_month m
JOIN main_prod.retail.dim_region                 r USING (region_id)
WHERE m.month BETWEEN :start_date AND :end_date
  AND (:region IS NULL OR r.region_name = :region)
GROUP BY r.region_name, m.month;

-- Dataset 2: ds_top_products
--   Backs the top-products bar chart and the product-category table.
SELECT p.category, p.product_name, SUM(o.revenue) AS revenue
FROM main_prod.retail.mv_top_products_this_quarter o
JOIN main_prod.retail.dim_product                  p USING (product_id)
WHERE (:region IS NULL OR o.region_name = :region)
GROUP BY p.category, p.product_name;

-- Dataset 3: ds_churn_rate
--   Backs the churn KPI tile and the churn-by-region map.
SELECT r.region_name, m.month, m.churn_rate, m.last_month_customers
FROM main_prod.retail.mv_churn_by_region m
JOIN main_prod.retail.dim_region         r USING (region_id)
WHERE m.month >= DATEADD(month, -12, CURRENT_DATE())
  AND (:region IS NULL OR r.region_name = :region);

-- Dataset 4: ds_live_orders_in_flight
--   Federates to the operational Postgres (Chapter 38.7).
--   Live mode: every dashboard load hits Postgres.
SELECT region_id, COUNT(*) AS in_flight_count
FROM pg_orders_live.public.orders_in_progress
WHERE placed_at >= NOW() - INTERVAL '2 hours'
GROUP BY region_id;
