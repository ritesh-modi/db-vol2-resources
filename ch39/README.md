# Chapter 39 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 39.1 | `listing_39_01_python_sql_connector_shape.py` | python | Python SQL Connector: the shape every driver follows. |
| 39.2 | `listing_39_02_steps_publish_workbook_sp.sh` | bash | Steps to publish a workbook with SP auth: |
| 39.3 | `listing_39_03_power_bi_sp_auth.sh` | bash | Power BI SP auth setup: |
| 39.4 | `listing_39_04_looker_admin_ui_connections.txt` | other | Looker admin UI: Connections > Add Connection. |
| 39.5 | `listing_39_05_models_retail_gold_orders.lkml` | lookml | models/retail/gold_orders.view.lkml |
| 39.6 | `listing_39_06_install_venv_databricks_notebook.sh` | bash | Install (in a venv or a Databricks notebook). |
| 39.7 | `listing_39_07_fct_orders.sql` | sql | models/intermediate/fct_orders |
| 39.8 | `listing_39_08_time_setup_sp_pattern.txt` | other | One-time setup per SP. The pattern from Chapter 27 Section 27.2. |
| 39.9 | `listing_39_09_rotation_runbook_every_90.txt` | other | Rotation runbook. Every 90 days, in four steps. |
| 39.10 | `listing_39_10_create_tableau_sp_setup.txt` | other | Create the Tableau SP with the setup script from Section 39.8. |
| 39.11 | `listing_39_11_snippet.sql` | sql | extracted listing |
| 39.12 | `listing_39_12_author_clicks_server_publish.txt` | other | The author clicks Server > Publish Workbook... |
| 39.13 | `listing_39_13_snippet.sql` | sql | extracted listing |

`_runtime.py` provides local fallbacks for `spark` and `dlt` so Python
listings import cleanly outside Databricks.
