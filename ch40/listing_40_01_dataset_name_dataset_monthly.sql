-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 40, Listing 40.1 - Dataset name: dataset_monthly_revenue
--
 

-- Dataset name: dataset_monthly_revenue
--
-- Backs the KPI tile, the revenue-by-region bar chart, and the
-- revenue-trend line chart. One query, three widgets.
--
-- The query references a metric view named monthly_revenue. The metric
-- view embeds the join to dim_region so the dashboard query stays flat,
-- and exposes revenue and order_count as named measures that any caller
-- can ask for via MEASURE(name).

SELECT
    region_name,
    month,
    MEASURE(revenue)     AS revenue,
    MEASURE(order_count) AS orders
FROM main_prod.retail.monthly_revenue
WHERE month BETWEEN :start_date::date AND :end_date::date
  AND (:region IS NULL OR region_name = :region)
GROUP BY region_name, month;

-- Three parameters: start_date, end_date, region.
-- :region IS NULL means "no filter" for the All case.
--
-- IMPORTANT: metric views forbid query-side JOINs (Databricks returns
-- METRIC_VIEW_JOIN_NOT_SUPPORTED). Every dimension the dashboard reads,
-- including region_name, has to be declared inside the metric view's
-- YAML body. The accompanying DDL below shows the supporting view; in a
-- real codebase the DDL lives in your transformation layer and the
-- dashboard dataset is just the SELECT above.
--
-- Supporting DDL (run once, not part of the dashboard dataset):
--
--   CREATE OR REPLACE VIEW main_prod.retail.monthly_revenue
--   WITH METRICS LANGUAGE YAML AS $$
--     version: 1.1
--     source: main_prod.retail.orders
--     filter: status = 'completed'
--     joins:
--       - name: region
--         source: main_prod.retail.dim_region
--         'on': source.region_id = region.region_id
--     dimensions:
--       - name: month
--         expr: source.month
--       - name: region_name
--         expr: region.region_name
--     measures:
--       - name: revenue
--         expr: SUM(source.revenue)
--       - name: order_count
--         expr: COUNT(DISTINCT source.order_id)
--   $$;
