-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 51, Listing 51.15 - Confidence-based fallback. Cheap Brick handles most rows; hard
--
 

-- Confidence-based fallback. Cheap Brick handles most rows; hard
-- ones escalate to a stronger foundation-model call.

WITH first_pass AS (
    SELECT
        review_id, review_text,
        ai_query('retail-sentiment',
                 named_struct('text', review_text)) AS first_result
    FROM main_prod.retail.daily_reviews
)
SELECT
    review_id,
    CASE
        WHEN first_result.confidence >= 0.80 THEN first_result.label
        -- Low confidence: ask Claude directly with a targeted prompt.
        ELSE ai_classify(
            review_text,
            array('positive', 'negative', 'neutral', 'escalation'),
            endpoint => 'databricks-meta-llama-3-3-70b-instruct'
        )
    END AS sentiment,
    CASE WHEN first_result.confidence >= 0.80 THEN 'brick'
         ELSE 'claude_fallback' END AS decided_by
FROM first_pass;
