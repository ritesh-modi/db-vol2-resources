-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 48, Listing 48.15 - The feedback join: predictions + outcomes + time window.

-- The feedback join: predictions + outcomes + time window.
-- Runs nightly at 02:00; writes to the labeled-dataset table.
--
-- The orders table is normalized (one row per order); SKUs live in
-- order_line_items. A CTE flattens line items back into a per-order
-- ARRAY so the recommendation→order match can use arrays_overlap().

WITH orders_with_skus AS (
    SELECT
        o.order_id,
        o.user_id,
        o.order_time,
        o.order_amount,
        array_agg(oli.sku) AS purchased_skus
    FROM main_prod.retail.orders o
    JOIN main_prod.retail.order_line_items oli
      ON oli.order_id = o.order_id
    GROUP BY o.order_id, o.user_id, o.order_time, o.order_amount
)
INSERT INTO main_prod.retail.recommender_labels
SELECT
    i.request_id,
    i.user_id,
    i.request_time                         AS prediction_ts,
    i.served_entity_version                AS model_version,
    i.response.picks                       AS recommended_skus,
    -- Did the user click on any recommended SKU in the next 24 hours?
    CASE WHEN c.clicked_sku IS NOT NULL THEN 1 ELSE 0 END AS clicked,
    -- Did they buy in the next 7 days (attributed conversion)?
    CASE WHEN o.order_id IS NOT NULL THEN 1 ELSE 0 END    AS converted,
    COALESCE(o.order_amount, 0)                            AS revenue,
    current_timestamp()                                    AS labeled_at
FROM main_prod.retail_ops.recommender_inference_payload i
LEFT JOIN main_prod.retail.click_events c
  ON c.user_id = i.user_id
 AND c.event_time BETWEEN i.request_time
                      AND i.request_time + INTERVAL 24 HOURS
 AND array_contains(i.response.picks, c.clicked_sku)
LEFT JOIN orders_with_skus o
  ON o.user_id = i.user_id
 AND o.order_time BETWEEN i.request_time
                      AND i.request_time + INTERVAL 7 DAYS
 AND arrays_overlap(i.response.picks, o.purchased_skus)
WHERE i.request_time BETWEEN current_date() - INTERVAL 8 DAYS
                         AND current_date() - INTERVAL 7 DAYS;
