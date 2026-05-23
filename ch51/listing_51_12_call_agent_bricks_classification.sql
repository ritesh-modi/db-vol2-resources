-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 51, Listing 51.12 - Call an Agent Bricks Classification endpoint from SQL.
--
 

-- Call an Agent Bricks Classification endpoint from SQL.
-- The endpoint name came from brick.deploy(...); the response is one
-- label per row.

SELECT
    review_id,
    review_text,
    ai_query(
        endpoint => 'retail-sentiment',
        request  => named_struct('text', review_text)
    ).label AS sentiment
FROM main_prod.retail.daily_reviews
WHERE review_date = current_date() - INTERVAL 1 DAY;

-- Call an Agent Bricks Extraction endpoint from SQL.
-- The response is a STRUCT matching the schema declared on the Brick.
SELECT
    review_id,
    ai_query(
        endpoint => 'retail-review-extractor',
        request  => named_struct('text', review_text)
    ) AS extracted
FROM main_prod.retail.daily_reviews;

-- Chain Classification and Extraction: tag first, extract second.
-- Reviews labeled 'escalation' get their fields pulled out for the
-- support queue.
WITH tagged AS (
    SELECT review_id, review_text,
           ai_query('retail-sentiment',
                    named_struct('text', review_text)).label AS label
    FROM main_prod.retail.daily_reviews
)
SELECT
    review_id,
    label,
    ai_query('retail-review-extractor',
             named_struct('text', review_text)) AS fields
FROM tagged
WHERE label = 'escalation';
