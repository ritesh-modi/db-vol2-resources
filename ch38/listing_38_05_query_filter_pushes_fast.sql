-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 38, Listing 38.5 - Query one: filter pushes down, fast.
--
 

-- Query one: filter pushes down, fast.
SELECT customer_id, email, signup_date
FROM snowflake_customers.public.customer_master
WHERE country_code = 'DE'
  AND signup_date >= '2025-01-01';
-- Under the hood, DBSQL sends Snowflake:
--   SELECT customer_id, email, signup_date FROM customer_master
--   WHERE country_code = 'DE' AND signup_date >= '2025-01-01'
-- Snowflake returns ~20K rows; DBSQL materialises them.

-- Query two: join across foreign and native. Filter pushes; join is local.
SELECT
    c.email,
    o.order_id,
    o.total_amount
FROM snowflake_customers.public.customer_master c
JOIN main_prod.retail.gold_orders o
    ON c.customer_id = o.customer_id
WHERE c.country_code = 'DE'
  AND o.order_date >= CURRENT_DATE() - INTERVAL 7 DAYS;
-- Under the hood:
--   Snowflake: SELECT customer_id, email FROM customer_master WHERE country_code = 'DE'
--   Databricks: SELECT customer_id, order_id, total_amount FROM gold_orders
--               WHERE order_date >= today-7
--   Join: runs locally in DBSQL.

-- Query three: UNWISE. Window function against a foreign table.
SELECT customer_id,
       ROW_NUMBER() OVER (PARTITION BY country_code ORDER BY signup_date) AS rn
FROM snowflake_customers.public.customer_master;
-- DBSQL cannot push the window down. Full table comes over the wire.
-- For a 10M-row table, this is a bad idea. Materialise into a local MV
-- if you need this shape repeatedly.
