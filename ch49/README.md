# Chapter 49 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 49.1 | `listing_49_01_create_timeseries_monitor_retail.py` | python | Create a TimeSeries monitor on the retail user-features table. |
| 49.2 | `listing_49_02_read_profile_drift_tables.sql` | sql | Read the profile and drift tables like any other UC tables. |
| 49.3 | `listing_49_03_snapshot_monitor_retail_product.py` | python | Snapshot monitor on the retail product catalog. The catalog gets |
| 49.4 | `listing_49_04_inference_monitor_retail_recommender.py` | python | Inference monitor on the retail recommender's inference table. |
| 49.5 | `listing_49_05_profile_table_s_schema.sql` | sql | The profile table's schema, simplified. Each monitor produces its |
| 49.6 | `listing_49_06_drift_metrics_table_where.sql` | sql | The drift metrics table is where alerts are born. Each row is one |
| 49.7 | `listing_49_07_inference_monitor_profile_metrics.sql` | sql | For an Inference monitor, the profile_metrics table also records |
| 49.8 | `listing_49_08_update_existing_monitor_add.py` | python | Update an existing monitor to add explicit thresholds on specific |
| 49.9 | `listing_49_09_custom_metrics_user_features.py` | python | Custom metrics on the user_features monitor. These run as part of |
| 49.10 | `listing_49_10_alert_query_runs_whatever.sql` | sql | The alert query. Runs on whatever schedule the alert is set to |
| 49.11 | `listing_49_11_create_alert_webhook_destination.py` | python | Create the alert with a webhook destination. The webhook payload |
| 49.12 | `listing_49_12_lakeflow_job_definition_bundle.yml` | yaml | Lakeflow Job definition in the bundle. Matches Chapter 48's retrain_on_drift |
| 49.13 | `listing_49_13_panel_1_drift_heatmap.sql` | sql | Panel 1: drift heatmap. One row per (feature, day) with a status. |
| 49.14 | `listing_49_14_retail_recommender_monitoring_bundle.yml` | yaml | retail_recommender_monitoring_bundle/databricks(excerpt) |

`_runtime.py` provides local fallbacks for `spark` and `dlt` so Python
listings import cleanly outside Databricks.
