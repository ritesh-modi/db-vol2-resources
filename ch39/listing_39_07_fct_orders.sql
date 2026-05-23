-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 39, Listing 39.7 - models/intermediate/fct_orders
--
 

-- models/intermediate/fct_orders.sql
{{ config(materialized='incremental',
          unique_key='order_id',
          incremental_strategy='merge',
          file_format='delta',
          cluster_by=['order_date', 'region_id'])
}}

SELECT
    o.order_id,
    o.customer_id,
    o.region_id,
    o.order_date,
    o.total_amount
FROM {{ ref('stg_orders') }} o

{% if is_incremental() %}
  WHERE o.order_date > (SELECT MAX(order_date) FROM {{ this }})
{% endif %}

-- Key clauses explained:
--   materialized=incremental : append new rows, don't rebuild
--   unique_key=order_id      : use MERGE on this key to deduplicate
--   cluster_by=[...]         : emit CLUSTER BY clause on the Delta table
--   {% if is_incremental() %}: only apply date filter on second+ runs
