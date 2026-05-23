# Chapter 54 — Capstone: End-to-End Retail Intelligence Platform

Every code listing from Chapter 54 as a standalone file.

| File | Type | Listing | What it is |
|---|---|---|---|
| `listing_54_01_bronze_ingestion.py` | SDP Python | 54.1 | Auto Loader + Lakeflow Connect bronze tables |
| `listing_54_02_silver_gold_medallion.py` | SDP Python | 54.2 | Silver cleanup + gold aggregates |
| `listing_54_03_feature_store.py` | Python | 54.3 | Feature Store register + publish to Lakebase |
| `listing_54_04_training_job.py` | Python | 54.4 | Weekly training with FeatureLookup + UC Registry |
| `listing_54_05_endpoint.yml` | DAB YAML | 54.5 | Model Serving endpoint + AI Gateway bundle resource |
| `listing_54_06_review_triage.py` | SDP Python | 54.6 | Agent Bricks sentiment + extraction via `ai_query` |
| `listing_54_07_lakebase_grants.sql` | SQL | 54.7 | Two-schema Lakebase GRANTs |
| `listing_54_08_app.py` | Streamlit | 54.8 | Retail support console UI |
| `listing_54_09_app_bundle.yml` | DAB YAML | 54.9 | Databricks App bundle resource |
| `listing_54_10_monitors.py` | Python | 54.10 | Lakehouse Monitoring across three profiles |
| `listing_54_11_eval_job.py` | Python | 54.11 | Nightly champion-vs-challenger evaluation |
| `listing_54_12_databricks.yml` | DAB YAML | 54.12 | Top-level bundle with dev/staging/prod targets |
| `listing_54_13_deploy_workflow.yml` | GitHub Actions | 54.13 | CI/CD workflow with gated promotions |

## How to run each file

- **SDP files (01, 02, 06):** deploy as an SDP pipeline. `dlt` is not a regular pip package; it's available inside the Databricks runtime when the file is the pipeline's source. Reference: Chapter 27.
- **Python files (03, 04, 10, 11):** run as a Databricks notebook or a job task. They use `spark`, `dbutils`, and the Databricks SDK, which are injected by the runtime.
- **YAML bundle files (05, 09, 12):** live under `resources/` (or the bundle root, for `databricks.yml`). Deploy via `databricks bundle deploy`.
- **SQL file (07):** run in a DBSQL editor against the Unity Catalog metastore.
- **Streamlit app (08):** package as a Databricks App; deploy via the app bundle resource in `09`.
- **GitHub workflow (13):** place at `.github/workflows/deploy.yml` in the repo root.
