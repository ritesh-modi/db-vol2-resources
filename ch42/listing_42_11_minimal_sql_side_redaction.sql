-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.11 - Minimal SQL-side redaction: strip emails, phones, and card fragments
--
 

-- Minimal SQL-side redaction: strip emails, phones, and card fragments
-- before the text ever reaches the model. Good enough for informal
-- pipelines; the AI Gateway is better for anything in production.
WITH redacted AS (
    SELECT
        review_id,
        regexp_replace(
            regexp_replace(
                regexp_replace(
                    review_text,
                    '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}',
                    '<EMAIL>'
                ),
                '\\+?[0-9][0-9\\- ]{6,}',
                '<PHONE>'
            ),
            '[0-9]{4}[- ]?[0-9]{4}[- ]?[0-9]{4}[- ]?[0-9]{4}',
            '<CARD>'
        ) AS clean_text
    FROM silver_reviews
)
SELECT
    review_id,
    ai_classify(clean_text, array('positive','negative','neutral')) AS sentiment
FROM redacted;
