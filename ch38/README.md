# Chapter 38 — Extracted Code Listings (v4)

Chapter 38 covers Databricks SQL warehouses, BI workloads, materialized
views, federated catalogs, parameterized queries, scheduled queries,
and alerts.

| Listing | File | Type | Description |
|---|---|---|---|
| 38.1 | `listing_38_01_create_warehouse_right_auto.sh` | bash | Create a warehouse via the Databricks CLI with appropriate auto-stop settings. |
| 38.2 | `listing_38_02_1_slowest_bi_queries.sql` | sql | Three queries against `system.query.history`. |
| 38.3 | `listing_38_03_pre_aggregated_revenue_region.sql` | sql | `CREATE MATERIALIZED VIEW … SCHEDULE CRON …`, `REFRESH`, `DESCRIBE EXTENDED`. |
| 38.4 | `listing_38_04_step_1_connection_stores.sql` | sql | `CREATE CONNECTION TYPE SNOWFLAKE` + `CREATE FOREIGN CATALOG`. |
| 38.5 | `listing_38_05_query_filter_pushes_fast.sql` | sql | Three federated queries; filter pushdown behavior. |
| 38.6 | `listing_38_06_parameterised_query_start_date.sql` | sql | `:start_date` / `:region_list` UI-parameter syntax. |
| 38.7 | `listing_38_07_dbsql_sql_editor_click.sql` | sql | Scheduled query setup. |
| 38.8 | `listing_38_08_create_alert_databricks_sdk.py` | python | `w.alerts.create(...)` via the SDK. |
| 38.9 | `listing_38_09_medium_serverless_warehouse_auto.sh` | bash | Medium serverless warehouse for an executive BI workload. |
| 38.10 | `listing_38_10_2a_revenue_region_month.sql` | sql | Four `CREATE MATERIALIZED VIEW` statements. |
| 38.11 | `listing_38_11_operational_postgres_azure_db.sql` | sql | `CREATE CONNECTION TYPE POSTGRESQL` + `CREATE FOREIGN CATALOG`. |
| 38.12 | `listing_38_12_scheduled_query_07_55.sql` | sql | Scheduled query SQL. |

## Running the listings

### Prerequisites

```bash
set -a && source /Users/riteshmodi/books/new_spark/sparkbook/databricks/.env && set +a
```

### A SQL Warehouse for the DDL / query listings

Use Listing 38.1 itself to provision a routine BI warehouse, or
provision a small one for testing:

```bash
bash listing_38_01_create_warehouse_right_auto.sh

# Or, a 2X-Small for cheap iteration:
databricks warehouses create --json '{
  "name": "ch38_test", "cluster_size": "2X-Small",
  "min_num_clusters": 1, "max_num_clusters": 1, "auto_stop_mins": 10,
  "enable_serverless_compute": true, "warehouse_type": "PRO"
}'
```

### Sandbox tables for the worked example

```sql
CREATE SCHEMA IF NOT EXISTS main.ch38_test;

CREATE TABLE main.ch38_test.gold_orders AS
SELECT o_orderkey AS order_id, o_custkey AS customer_id,
       o_orderdate AS order_date, o_orderpriority AS priority,
       CAST(o_totalprice AS DECIMAL(18,2)) AS total_amount,
       CASE WHEN o_orderstatus = 'F' THEN 'completed' ELSE 'open' END AS order_status,
       CAST(MOD(o_custkey, 5) AS BIGINT) AS region_id,
       CAST(MOD(o_orderkey, 50) AS BIGINT) AS product_id
FROM samples.tpch.orders WHERE o_orderdate >= DATE'1995-01-01' LIMIT 50000;

CREATE TABLE main.ch38_test.dim_region (region_id BIGINT, region_name STRING);
INSERT INTO main.ch38_test.dim_region VALUES
  (0,'EMEA'), (1,'AMER'), (2,'APAC'), (3,'LATAM'), (4,'GLOBAL');
```

### Cleanup

```sql
DROP SCHEMA IF EXISTS main.ch38_test CASCADE;
```
plus `databricks warehouses delete <id>`.
