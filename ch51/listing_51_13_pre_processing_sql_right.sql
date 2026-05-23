-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 51, Listing 51.13 - Pre-processing in SQL, right before the Brick call. This pattern
--
 

-- Pre-processing in SQL, right before the Brick call. This pattern
-- lives in an SDP transformation upstream of any Brick invocation.

WITH normalized AS (
    SELECT
        review_id,
        customer_id,
        -- 1. Translate to English if needed; ai_translate from Chapter 42.
        ai_translate(review_text, 'en') AS review_text_en,
        -- 2. Trim to the most recent exchange (emails, threaded reviews).
        regexp_extract(review_text, '^([^\n]+\n){1,20}', 0) AS review_trimmed,
        -- 3. Strip HTML / markdown if the upstream feed is messy.
        regexp_replace(review_text, '<[^>]+>', '') AS review_plain
    FROM main_prod.retail.raw_reviews
)
SELECT
    review_id,
    ai_query('retail-sentiment',
             named_struct('text', review_plain)).label AS sentiment
FROM normalized;
