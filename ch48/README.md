# Chapter 48 — Extracted Code Listings (v4) — MLOps / Model Lifecycle

Chapter 48 covers UC Model Registry aliases, dev → staging → prod
promotion gates, champion-challenger / canary rollouts, drift detection,
shadow mode, and the feedback joins that close the loop on predictions.

| Listing | File | Type | Description |
|---|---|---|---|
| 48.1 | `listing_48_01_five_calls_cover_95.py` | python | The five alias operations: set, read, delete, list, build model URI. |
| 48.2 | `listing_48_02_dev_staging_promotion_gate.py` | python | `promote_dev_to_staging` gate with eval-tag deltas. |
| 48.3 | `listing_48_03_staging_prod_promotion_invoked.py` | python | `promote_staging_to_prod` with approval-ticket tagging. |
| 48.4 | `listing_48_04_configure_endpoint_champion_challenger.py` | python | Endpoint config for champion-and-challenger traffic split. |
| 48.5 | `listing_48_05_champion_challenger_analysis_conversion.sql` | sql | Conversion lift query over 7-day arm-vs-arm. |
| 48.6 | `listing_48_06_canary_roll_four_steps.py` | python | `RAMP = [(97,3),(75,25),(50,50),(0,100)]` canary loop. |
| 48.7 | `listing_48_07_guardrail_check_traffic_split.py` | python | `guardrails_pass(...)` invoked before each ramp step. |
| 48.8 | `listing_48_08_lakeflow_job_fires_drift.py` | python | Drift-triggered retrain Lakeflow job entry-point. |
| 48.9 | `listing_48_09_query_every_incident_starts.sql` | sql | `system.access.audit` query tracing alias moves. |
| 48.10 | `listing_48_10_combine_alias_history_training.py` | python | Combine alias history + training-run metadata for incidents. |
| 48.11 | `listing_48_11_databricks_top_level_bundle.yml` | yaml | DAB top-level bundle for MLOps. |
| 48.12 | `listing_48_12_daily_operations_bundle_every.sh` | bash | Daily DAB CLI operations. |
| 48.13 | `listing_48_13_shadow_mode_call_challenger.py` | python | Shadow-call pattern: fire challenger async, never block user. |
| 48.14 | `listing_48_14_drift_detection_psi_population.py` | python | PSI drift gauge with Laplace smoothing. |
| 48.15 | `listing_48_15_feedback_join_predictions_outcomes.sql` | sql | Feedback join: predictions × clicks × orders. |
| 48.16 | `listing_48_16_training_window_sensitivity_analysis.py` | python | Quarterly training-window sweep. |
| 48.17 | `listing_48_17_inference_time_monitoring_runs.sql` | sql | Hourly inference-table monitoring rollup. |
| 48.18 | `listing_48_18_deploy_v2_seven_step.py` | python | The seven-step deploy runbook as one executable. |

## Running the listings

### Prerequisites

```bash
set -a && source /Users/riteshmodi/books/new_spark/sparkbook/databricks/.env && set +a
source /Users/riteshmodi/books/new_spark/sparkbook/.venv/bin/activate
pip install "setuptools<70" mlflow scikit-learn databricks-sdk pyspark databricks-connect
```

### MLflow client setup (from a local shell)

Inside a Databricks notebook these are automatic; from a local
shell or CI runner the caller must:

```python
import mlflow
mlflow.set_tracking_uri("databricks")
mlflow.set_registry_uri("databricks-uc")
mlflow.set_experiment("/Users/<your-email>/ch48_experiment")
```

### Sandbox tables for the worked example

```sql
CREATE SCHEMA IF NOT EXISTS main.ch48_test;

-- Orders, line-items (for 48.15 feedback join), click events, inference payload
CREATE TABLE main.ch48_test.orders (
  order_id STRING, user_id BIGINT, order_time TIMESTAMP, order_amount DOUBLE
) USING DELTA;

CREATE TABLE main.ch48_test.order_line_items (
  order_id STRING, sku STRING
) USING DELTA;

CREATE TABLE main.ch48_test.click_events (
  user_id BIGINT, event_time TIMESTAMP, clicked_sku STRING,
  clicked INT, order_amount DOUBLE
) USING DELTA;

CREATE TABLE main.ch48_test.recommender_inference_payload (
  request_id STRING, user_id BIGINT, request_time TIMESTAMP,
  served_entity_name STRING, served_entity_version STRING,
  status_code INT, execution_duration_ms BIGINT,
  request STRUCT<user_id: BIGINT>,
  response STRUCT<picks: ARRAY<STRING>, predictions: ARRAY<STRING>, refusal_reason: STRING>
) USING DELTA;
```

### Cleanup

```python
from mlflow.tracking import MlflowClient
MlflowClient().delete_registered_model(name="main.ch48_test.recommender_model")
```

```sql
DROP SCHEMA IF EXISTS main.ch48_test CASCADE;
```
