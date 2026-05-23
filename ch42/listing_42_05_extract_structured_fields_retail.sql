-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.5 - Extract structured fields from a retail review.
--
-- The chapter's original draft used a SQL-typed column-list as the
-- `schema` argument to `ai_extract`. That form is rejected with
-- `AI_FUNCTION_COMPILATION_ERROR: Could not parse the provided schema`.
-- The real form is a JSON-array string of field names (optionally a
-- richer JSON object with per-field descriptions for steering).

-- Extract structured fields from a retail review (minimal schema).
SELECT
    review_id,
    review_text,
    extracted:response:product_mentioned:value AS product_mentioned,
    extracted:response:issue_type:value        AS issue_type,
    extracted:response:severity:value          AS severity
FROM (
    SELECT
        review_id,
        review_text,
        ai_extract(
            review_text,
            '["product_mentioned", "issue_type", "severity"]'
        ) AS extracted
    FROM main_prod.retail.gold_reviews
    WHERE review_date >= CURRENT_DATE() - INTERVAL 7 DAYS
);

-- Richer schema with per-field descriptions to steer the model's
-- vocabulary. The JSON-object form lets you supply both a description
-- and (optionally) allowed values per field.
SELECT
    review_id,
    ai_extract(
        review_text,
        '{
          "product_mentioned":   "The product name exactly as the customer wrote it",
          "issue_type":          "One of: defect, shipping, billing, feature_request, other",
          "severity":            "One of: low, medium, high. High means immediate action.",
          "recommended_action":  "One of: refund, replace, escalate, reply, none",
          "urgent":              "TRUE if customer mentions time-sensitivity (boolean)"
        }'
    ) AS fields
FROM main_prod.retail.gold_reviews;

-- Persist the extracted fields to a silver table so downstream reads
-- don't pay the extraction cost every time.
INSERT INTO main_prod.retail.silver_reviews_extracted
SELECT
    review_id,
    review_date,
    fields:response:product_mentioned:value  AS product_mentioned,
    fields:response:issue_type:value         AS issue_type,
    fields:response:severity:value           AS severity,
    fields:response:recommended_action:value AS recommended_action,
    CAST(fields:response:urgent:value AS BOOLEAN) AS urgent
FROM (
    SELECT review_id, review_date,
           ai_extract(
               review_text,
               '["product_mentioned", "issue_type", "severity", "recommended_action", "urgent"]'
           ) AS fields
    FROM main_prod.retail.gold_reviews
    WHERE review_id NOT IN (SELECT review_id FROM main_prod.retail.silver_reviews_extracted)
);
