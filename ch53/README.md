# Chapter 53 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 53.1 | `listing_53_01_grant_permissions_lakebase_schema.sql` | sql | Grant permissions on a Lakebase schema the same way you would on |
| 53.2 | `listing_53_02_create_lakebase_instance_time.py` | python | Create a Lakebase instance. One-time setup per workspace or per |
| 53.3 | `listing_53_03_connection_databricks_app_s.py` | python | Connection from a Databricks App's Python code. The app's SP is |
| 53.4 | `listing_53_04_reverse_etl_lakeflow_job.py` | python | Reverse-ETL via a Lakeflow Job. Runs hourly; takes the latest customer |
| 53.5 | `listing_53_05_enable_cdc_lakebase_table.py` | python | Enable CDC on a Lakebase table. The platform reads the Postgres |
| 53.6 | `listing_53_06_checkout_transaction_four_writes.py` | python | A checkout transaction: four writes that must all succeed or all fail. |
| 53.7 | `listing_53_07_lakebase_schema_retail_session.sql` | sql | Lakebase schema for retail session state. Created once via psql or |
| 53.8 | `listing_53_08_databricks_app_s_code.py` | python | The Databricks App's code for adding a product to the cart. |
| 53.9 | `listing_53_09_enable_cdc_lakebase_session.py` | python | Enable CDC from the Lakebase session tables to UC bronze Delta. |

`_runtime.py` provides local fallbacks for `spark` and `dlt` so Python
listings import cleanly outside Databricks.
