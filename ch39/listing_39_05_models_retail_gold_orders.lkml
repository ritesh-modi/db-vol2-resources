# DEPLOY WITH: commit under your LookML project; Looker pulls changes on model refresh
#
# Chapter 39, Listing 39.5 - models/retail/gold_orders.view.lkml
#
# Extracted from the chapter generator script.

# models/retail/gold_orders.view.lkml
view: gold_orders {
  sql_table_name: main_prod.retail.gold_orders ;;

  dimension: order_id         { primary_key: yes sql: ${TABLE}.order_id ;; }
  dimension: customer_id      { sql: ${TABLE}.customer_id ;; }
  dimension: region_id        { sql: ${TABLE}.region_id ;; }
  dimension: order_date       { type: date sql: ${TABLE}.order_date ;; }
  dimension: total_amount     { type: number sql: ${TABLE}.total_amount ;;
                                value_format: "$#,##0.00" }

  measure: revenue            { type: sum sql: ${total_amount} ;; }
  measure: distinct_customers { type: count_distinct sql: ${customer_id} ;; }
  measure: order_count        { type: count }
}
