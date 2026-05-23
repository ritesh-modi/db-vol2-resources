-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 49, Listing 49.5 - The profile table's schema, simplified. Each monitor produces its
--
 

-- The profile table's schema, simplified. Each monitor produces its
-- own profile_metrics table; the naming follows the monitor's output
-- schema + source table name.

DESCRIBE main_prod.retail_ops.user_features_profile_metrics;

-- Key columns you'll actually query:
--   window                  STRUCT<start: TIMESTAMP, end: TIMESTAMP>
--   granularity             STRING  ('1 day' | '1 week')
--   slice_key               STRING  (the SQL expr, not the value)
--   slice_value             STRING  (the actual value for this slice)
--   column_name             STRING
--   log_type                STRING  ('INPUT' for TimeSeries/Snapshot;
--                                    'INPUT'|'PREDICTION'|'LABEL' for Inference)
--   count                   BIGINT
--   num_nulls               BIGINT
--   num_distinct            BIGINT
--   min, max                DOUBLE | STRING | TIMESTAMP
--   avg, stddev             DOUBLE
--   quantiles               STRUCT<q25: DOUBLE, q50: DOUBLE, q75: DOUBLE, ...>
--   frequent_values         ARRAY<STRUCT<value: STRING, count: BIGINT>>

-- Classic incident query: show me what changed between yesterday and
-- the day before for spend_30d.
WITH by_day AS (
    SELECT
        window.start           AS day,
        count,
        num_nulls,
        avg, stddev,
        quantiles.q50          AS median,
        min, max
    FROM main_prod.retail_ops.user_features_profile_metrics
    WHERE column_name = 'spend_30d'
      AND slice_value IS NULL        -- aggregate across all slices
      AND granularity = '1 day'
      AND window.end >= current_timestamp() - INTERVAL 3 DAYS
)
SELECT
    day,
    count,
    num_nulls,
    ROUND(median, 2)  AS p50,
    ROUND(avg, 2)     AS mean,
    ROUND(stddev, 2)  AS std
FROM by_day
ORDER BY day;
