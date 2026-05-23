-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.7 - Univariate: forecast daily revenue for the next 30 days.
--
-- Real AI_FORECAST signature (verified against the Databricks SQL docs):
--   ai_forecast(observed TABLE,
--               horizon  DATE | TIMESTAMP | STRING,     -- end of forecast window
--               time_col STRING,
--               value_col STRING | ARRAY<STRING>,
--               group_col STRING | ARRAY<STRING> = NULL,
--               prediction_interval_width DOUBLE = 0.95,
--               frequency STRING = 'auto',              -- pandas offset alias or 'auto'
--               seed INTEGER = NULL,
--               parameters STRING = '{}')
-- Output columns per value `v`: `{v}_forecast, {v}_upper, {v}_lower` (single
-- CI controlled by `prediction_interval_width`). The chapter's original
-- draft used `horizon => 30` (integer count), `frequency => 'DAY'` (not a
-- valid offset alias), and claimed `revenue_lower_80 / upper_95` columns
-- that don't exist.

-- Univariate: forecast daily revenue through 30 days from today.
SELECT *
FROM AI_FORECAST(
    TABLE(main_prod.retail.mv_daily_revenue),
    horizon   => date_add(current_date(), 30),
    time_col  => 'order_date',
    value_col => 'revenue',
    frequency => 'D'                       -- pandas offset: D = daily
);
-- Output columns:
--   order_date       : date in the forecast horizon
--   revenue_forecast : point forecast
--   revenue_upper    : 95% CI upper bound (default; tunable via prediction_interval_width)
--   revenue_lower    : 95% CI lower bound

-- Multivariate: forecast revenue AND orders together; one forecast per region.
SELECT *
FROM AI_FORECAST(
    TABLE(main_prod.retail.mv_daily_revenue),
    horizon   => date_add(current_date(), 30),
    time_col  => 'order_date',
    value_col => ARRAY('revenue', 'orders'),
    group_col => ARRAY('region_id'),
    frequency => 'D'
);

-- Pipe the forecast into a Lakeview dashboard.
-- Materialized view that refreshes daily.
CREATE MATERIALIZED VIEW main_prod.retail.mv_revenue_forecast
    SCHEDULE CRON '0 0 3 * * ?' AT TIME ZONE 'Europe/London'
AS
SELECT order_date, revenue_forecast, revenue_upper, revenue_lower
FROM AI_FORECAST(
    TABLE(main_prod.retail.mv_daily_revenue),
    horizon   => date_add(current_date(), 30),
    time_col  => 'order_date',
    value_col => 'revenue',
    frequency => 'D'
);
