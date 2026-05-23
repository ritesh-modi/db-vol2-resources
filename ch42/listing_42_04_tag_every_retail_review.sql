-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.4 - Tag every retail review as positive / negative / neutral / escalation.
--
 

-- Tag every retail review as positive / negative / neutral / escalation.
SELECT
    review_id,
    review_text,
    ai_classify(
        review_text,
        ARRAY('positive', 'negative', 'neutral', 'escalation')
    ) AS sentiment_label
FROM main_prod.retail.gold_reviews
WHERE review_date >= CURRENT_DATE() - INTERVAL 7 DAYS;

-- Richer labels + a custom prompt prefix for disambiguation.
SELECT
    review_id,
    ai_classify(
        review_text,
        ARRAY(
            'compliment_product',
            'compliment_service',
            'complaint_product_defect',
            'complaint_shipping',
            'complaint_billing',
            'request_refund',
            'question_about_features',
            'other'
        ),
        -- Optional instruction that refines the classification.
        prompt_prefix => 'Classify this retail review by what the customer is doing.'
    ) AS intent_label
FROM main_prod.retail.gold_reviews;

-- Use the label in downstream logic: MERGE the classification back into
-- the reviews table so future readers see the pre-computed tag.
MERGE INTO main_prod.retail.gold_reviews target
USING (
    SELECT review_id,
           ai_classify(review_text,
                       ARRAY('positive','negative','neutral','escalation'))
               AS sentiment_label
    FROM main_prod.retail.gold_reviews
    WHERE sentiment_label IS NULL
) source
    ON target.review_id = source.review_id
WHEN MATCHED THEN UPDATE SET sentiment_label = source.sentiment_label;
