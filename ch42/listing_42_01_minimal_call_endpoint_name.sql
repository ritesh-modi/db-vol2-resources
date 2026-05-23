-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.1 - The minimal call: endpoint name and a prompt, returns the model's text.
--
 

-- The minimal call: endpoint name and a prompt, returns the model's text.
SELECT ai_query(
    endpoint => 'databricks-meta-llama-3-3-70b-instruct',
    request  => 'Summarize this review in one sentence: ' || r.review_text
) AS summary
FROM main_prod.retail.gold_reviews r
WHERE r.review_date = CURRENT_DATE() - INTERVAL 1 DAY
LIMIT 100;

-- A structured-output variant that returns JSON, with schema enforcement.
SELECT ai_query(
    endpoint => 'databricks-meta-llama-3-3-70b-instruct',
    request  => 'Extract the product name and the customer sentiment '
                'from this review as JSON with keys product and sentiment. '
                'Review: ' || r.review_text,
    response_format => '{"type": "json_object", "schema": {'
                      '"product": "STRING", "sentiment": "STRING"}}'
) AS extracted
FROM main_prod.retail.gold_reviews r
LIMIT 100;

-- Pointing at a specific foundation model via its pay-per-token endpoint,
-- or at a custom fine-tuned endpoint you deployed yourself.
SELECT ai_query(
    endpoint => 'retail-sentiment-v3',   -- a custom endpoint from Ch 48
    request  => r.review_text
) AS sentiment
FROM main_prod.retail.gold_reviews r;
