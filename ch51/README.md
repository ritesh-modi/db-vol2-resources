# Chapter 51 — Extracted Code Listings

| Listing | File | Type | Description |
|---|---|---|---|
| 51.1 | `listing_51_01_seed_table_review_sentiment.sql` | sql | The seed table for a review-sentiment Classification Brick. |
| 51.2 | `listing_51_02_create_classification_agent_brick.py` | python | Create a Classification Agent Brick from the seed table. |
| 51.3 | `listing_51_03_inspect_what_platform_built.py` | python | Inspect what the platform built. |
| 51.4 | `listing_51_04_inspect_synthetic_data_agent.sql` | sql | Inspect the synthetic data Agent Bricks generated for the Brick. |
| 51.5 | `listing_51_05_programmatically_enqueue_borderline_case.py` | python | Programmatically enqueue borderline cases for review. |
| 51.6 | `listing_51_06_create_information_extraction_brick.py` | python | Create an Information Extraction Brick from a schema. |
| 51.7 | `listing_51_07_seed_table_extraction_brick.sql` | sql | Seed table for the Extraction Brick. The extracted_json column |
| 51.8 | `listing_51_08_attach_custom_metric_classification.py` | python | Attach a custom metric to the Classification Brick: false negatives |
| 51.9 | `listing_51_09_inspect_frontier_pick_point.py` | python | Inspect the frontier and pick a point programmatically. |
| 51.10 | `listing_51_10_deploy_brick_call_endpoint.py` | python | Deploy the Brick. One call; the endpoint shows up in the Serving UI. |
| 51.11 | `listing_51_11_caller_code_identical_any.py` | python | Caller code is identical to any Model Serving call. |
| 51.12 | `listing_51_12_call_agent_bricks_classification.sql` | sql | Call an Agent Bricks Classification endpoint from SQL. |
| 51.13 | `listing_51_13_pre_processing_sql_right.sql` | sql | Pre-processing in SQL, right before the Brick call. This pattern |
| 51.14 | `listing_51_14_post_processing_extraction_brick.py` | python | Post-processing the Extraction Brick output with business rules. |
| 51.15 | `listing_51_15_confidence_based_fallback_cheap.sql` | sql | Confidence-based fallback. Cheap Brick handles most rows; hard |
| 51.16 | `listing_51_16_retail_reviews_pipeline.py` | python | retail_reviews_pipeline |
| 51.17 | `listing_51_17_support_queue_lakebase_table.py` | python | The support queue is a Lakebase table the support app reads from. |

`_runtime.py` provides local fallbacks for `spark` and `dlt` so Python
listings import cleanly outside Databricks.
