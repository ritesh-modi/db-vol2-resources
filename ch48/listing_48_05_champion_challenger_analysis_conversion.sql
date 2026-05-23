-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 48, Listing 48.5 - Champion-and-challenger analysis: conversion lift over a 7-day run.

-- Champion-and-challenger analysis: conversion lift over a 7-day run.
-- Joins inference rows with downstream click events on (user_id +
-- 24-hour event window after the recommendation).

WITH inferences AS (
    SELECT
        request_id,
        user_id,
        served_entity_name AS arm,
        request_time
    FROM main_prod.retail_ops.recommender_inference_payload
    WHERE request_time >= current_timestamp() - INTERVAL 7 DAYS
      AND served_entity_name IN ('champion', 'challenger')
),
outcomes AS (
    -- User-level aggregation of the business metric.
    -- Attribution: any click by the same user within 24h of an
    -- inference is credited to that inference's arm.
    SELECT
        i.arm,
        i.user_id,
        max(c.clicked)      AS any_click,
        sum(c.order_amount) AS revenue,
        count(*)            AS impressions
    FROM inferences i
    LEFT JOIN main_prod.retail.click_events c
      ON c.user_id = i.user_id
     AND c.event_time BETWEEN i.request_time
                          AND i.request_time + INTERVAL 24 HOURS
    GROUP BY i.arm, i.user_id
),
summary AS (
    SELECT
        arm,
        count(DISTINCT user_id)                            AS users,
        avg(CASE WHEN any_click > 0 THEN 1.0 ELSE 0.0 END) AS ctr,
        avg(revenue)                                       AS avg_revenue_per_user
    FROM outcomes
    GROUP BY arm
)
SELECT
    s.arm,
    s.users,
    s.ctr,
    s.avg_revenue_per_user,
    -- Lift of challenger over champion on each metric.
    s.ctr                  - (SELECT ctr FROM summary WHERE arm='champion') AS ctr_delta,
    s.avg_revenue_per_user - (SELECT avg_revenue_per_user FROM summary WHERE arm='champion')
        AS revenue_delta
FROM summary s;
