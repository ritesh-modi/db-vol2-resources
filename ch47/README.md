# Chapter 47 — Extracted Code Listings (v4) — Feature Engineering / Feature Store

Chapter 47 covers UC-native Feature Tables: registering features for ML
training, point-in-time correctness via the as-of join, leakage detection,
the audit/permission patterns for production feature pipelines, and the
online-mirror flow that lets a serving endpoint hydrate features by key.

| Listing | File | Type | Description |
|---|---|---|---|
| 47.1 | `listing_47_01_compute_user_features_raw.txt` | reference | Compute user features from raw events. |
| 47.2 | `listing_47_02_register_uc_feature_table.py` | python | `FeatureEngineeringClient.create_table` for user_features. |
| 47.3 | `listing_47_03_ways_read_same_feature.py` | python | Three read patterns. |
| 47.4 | `listing_47_04_training_dataset_point_time.py` | python | `create_training_set` with point-in-time as-of join. |
| 47.5 | `listing_47_05_leakage_detection_check_run.py` | python | Post-build leakage check. |
| 47.6 | `listing_47_06_user_features_pipeline.py` | python | SDP `@dlt.table` pipeline. |
| 47.7 | `listing_47_07_register_sdp_produced_gold.py` | python | Register an SDP-produced table as a feature table. |
| 47.8 | `listing_47_08_train_retail_recommender_using.py` | python | Train a recommender using FS-hydrated features. |
| 47.9 | `listing_47_09_publish_feature_table_lakebase.py` | python | Publish to a Lakebase online store via `DatabricksOnlineStore`. |
| 47.10 | `listing_47_10_serving_side_caller_sends.py` | python | Serving-side feature hydration. |
| 47.11 | `listing_47_11_training_serving_parity_check.py` | python | Scheduled parity check. |
| 47.12 | `listing_47_12_search_catalog_feature_tables.sql` | sql | Catalog search queries. |
| 47.13 | `listing_47_13_which_jobs_have_read.sql` | sql | `system.access.table_lineage` reads. |
| 47.14 | `listing_47_14_standard_permission_grid_production.sql` | sql | OWNER + GRANT permission grid (uses application_id GUID placeholders). |
| 47.15 | `listing_47_15_register_feature_table.py` | python | Job version of 47.7. |
| 47.16 | `listing_47_16_publish_online.py` | python | Job version of 47.9. |
| 47.17 | `listing_47_17_jobs_parity_check_abridged.py` | python | Job version of 47.11. |
| 47.18 | `listing_47_18_velocity_stack_pattern_single.py` | python | Streaming velocity-stack pattern. |

## Running the listings

### Prerequisites

```bash
set -a && source /Users/riteshmodi/books/new_spark/sparkbook/databricks/.env && set +a
source /Users/riteshmodi/books/new_spark/sparkbook/.venv/bin/activate

# pyspark + databricks-connect cannot coexist — pick databricks-connect
pip uninstall -y pyspark pyspark-connect
pip install \
  "setuptools<70" "protobuf>=6.33,<7" ipython zstandard "psycopg[binary]" \
  "databricks-connect==16.1.7" \
  databricks-feature-engineering databricks-sdk
```

### Sandbox tables

```sql
CREATE SCHEMA IF NOT EXISTS main.ch47_test;

CREATE TABLE main.ch47_test.user_features (
  user_id BIGINT NOT NULL,
  feature_ts DATE NOT NULL,
  orders_30d INT,
  spend_30d DOUBLE,
  days_since_last_order INT,
  top_category_90d STRING
) USING DELTA;

ALTER TABLE main.ch47_test.user_features
  ADD CONSTRAINT user_features_pk PRIMARY KEY (user_id, feature_ts TIMESERIES);
```

### Cleanup

```sql
DROP SCHEMA IF EXISTS main.ch47_test CASCADE;
```
