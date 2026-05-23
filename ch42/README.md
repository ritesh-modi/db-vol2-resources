# Chapter 42 — Extracted Code Listings (v4) — AI Functions

Chapter 42 covers the **AI Functions** family in Databricks SQL —
`ai_query`, `ai_classify`, `ai_extract`, `ai_gen`, `ai_translate`,
`ai_forecast`, `ai_parse_document`, and `VECTOR_SEARCH`.

| Listing | File | Type | Description |
|---|---|---|---|
| 42.1 | `listing_42_01_minimal_call_endpoint_name.sql` | sql | `ai_query(endpoint, request)` minimal call + JSON-structured-output variant. |
| 42.2 | `listing_42_02_semantic_search_product_description.sql` | sql | `VECTOR_SEARCH` table-valued function over a UC vector index. |
| 42.3 | `listing_42_03_parse_every_pdf_uc.sql` | sql | `ai_parse_document` over a UC Volume of PDFs, via `READ_FILES(format => 'binaryFile')` + `LATERAL VIEW POSEXPLODE`. |
| 42.4 | `listing_42_04_tag_every_retail_review.sql` | sql | `ai_classify(text, ARRAY(...))` — sentiment + escalation labelling. |
| 42.5 | `listing_42_05_extract_structured_fields_retail.sql` | sql | `ai_extract(text, '["field_a", "field_b", ...]')` with JSON-array and JSON-object schema variants. |
| 42.6 | `listing_42_06_summarize_each_review_sentence.sql` | sql | `ai_gen(prompt)` summary + draft reply. |
| 42.7 | `listing_42_07_univariate_forecast_daily_revenue.sql` | sql | `AI_FORECAST(TABLE(...), horizon => date, time_col, value_col, frequency => 'D')`. |
| 42.8 | `listing_42_08_ai_translate_translate_between.sql` | sql | `ai_translate(text, target_lang)`. |
| 42.9 | `listing_42_09_sdp_pipeline_classifies_extracts.py` | python | SDP pipeline applying classify + extract to streaming reviews. |
| 42.10 | `listing_42_10_retrieval_augmented_generation_sql.sql` | sql | RAG pattern: `VECTOR_SEARCH` → `ai_gen` in one SQL query. |
| 42.11 | `listing_42_11_minimal_sql_side_redaction.sql` | sql | Pure-SQL redaction chain (regex_replace) before AI call. |
| 42.12 | `listing_42_12_retail_reviews_enrichment.py` | python | End-to-end retail reviews enrichment pipeline. |

## Running the listings

### Prerequisites

```bash
set -a && source /Users/riteshmodi/books/new_spark/sparkbook/databricks/.env && set +a
```

### A SQL Warehouse + a Foundation Model serving endpoint

```bash
# Provision a small warehouse for AI Function calls
databricks warehouses create --json '{
  "name": "ch42_test", "cluster_size": "2X-Small",
  "min_num_clusters": 1, "max_num_clusters": 1, "auto_stop_mins": 10,
  "enable_serverless_compute": true, "warehouse_type": "PRO"
}'

# List the foundation-model endpoints available in the workspace
databricks api get /api/2.0/serving-endpoints \
  | python3 -c "import sys, json; [print(e['name']) for e in json.load(sys.stdin)['endpoints'] if 'FOUNDATION_MODEL_API' in str(e)]"
```

Common foundation-model endpoints: `databricks-meta-llama-3-3-70b-instruct`,
`databricks-claude-sonnet-4-5`, `databricks-gpt-oss-120b`,
`databricks-gte-large-en` (embeddings).

### Sandbox tables

```sql
CREATE SCHEMA IF NOT EXISTS main.ch42_test;

CREATE TABLE main.ch42_test.gold_reviews (
  review_id BIGINT, review_text STRING, review_date DATE
) USING DELTA;

INSERT INTO main.ch42_test.gold_reviews VALUES
  (1, 'These headphones are amazing! Battery lasts all day...', current_date() - INTERVAL 1 DAY),
  (2, 'Terrible experience. Phone screen cracked after dropping it once.', current_date() - INTERVAL 1 DAY),
  -- … etc.
  ;

-- 60-day daily revenue series for AI_FORECAST examples
CREATE TABLE main.ch42_test.mv_daily_revenue AS
SELECT DATE(date_sub(current_date(), 60 - i)) AS order_date,
       10000 + 500 * SIN(i / 7.0 * 3.14159) + 50 * i + RAND() * 200 AS revenue
FROM (SELECT explode(sequence(0, 59)) AS i);
```

### Cost note

Each `ai_*` call hits a real LLM and costs ~$0.001–$0.003 per row.

### Cleanup

```sql
DROP SCHEMA IF EXISTS main.ch42_test CASCADE;
```
