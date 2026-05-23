# Chapter 43 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 43.1 | `listing_43_01_surfaces_endpoint_all_do.py` | python | Three surfaces, one endpoint. All three do the same POST. |
| 43.2 | `listing_43_02_register_winning_run_s.py` | python | Register the winning run's model to Unity Catalog. |
| 43.3 | `listing_43_03_create_update_serving_endpoint.py` | python | Create (or update) the serving endpoint via the Python SDK. |
| 43.4 | `listing_43_04_first_call_notebook_confirm.py` | python | First call from a notebook to confirm the endpoint is alive and the |
| 43.5 | `listing_43_05_snippet.sql` | sql | extracted listing |
| 43.6 | `listing_43_06_call_built_foundation_model.py` | python | Call a built-in Foundation Model API endpoint from Python. |
| 43.7 | `listing_43_07_create_provisioned_throughput_endpoint.py` | python | Create a Provisioned Throughput endpoint backed by a hosted Llama model. |
| 43.8 | `listing_43_08_configure_gateway_redact_pii.py` | python | Configure the gateway to redact PII on a serving endpoint. |
| 43.9 | `listing_43_09_configure_routing_primary_llama.py` | python | Configure routing: primary to Llama, fall back to Claude on failure. |
| 43.10 | `listing_43_10_authenticate_production_workload_oauth.py` | python | Authenticate a production workload with OAuth M2M. |
| 43.11 | `listing_43_11_1_slow_request_triage.sql` | sql | 1) The slow-request triage query: p95 latency by hour for the last day. |
| 43.12 | `listing_43_12_full_serving_layer_bootstrap.py` | python | The full serving-layer bootstrap for the retail recommender. |
| 43.13 | `listing_43_13_databricks_app_calls_endpoint.py` | python | The Databricks App calls the endpoint on every page render. |

`_runtime.py` provides local fallbacks for `spark` and `dlt` so Python
listings import cleanly outside Databricks.
