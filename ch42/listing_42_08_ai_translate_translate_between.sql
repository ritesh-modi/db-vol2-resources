-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.8 - ai_translate: translate between languages in one call.
--
 

-- ai_translate: translate between languages in one call.
SELECT
    review_id,
    ai_translate(review_text, 'English') AS review_english,
    ai_translate(review_text, 'Spanish') AS review_spanish
FROM main_prod.retail.gold_reviews
WHERE language_detected NOT IN ('en', 'es');

-- ai_fix_grammar: clean typos and grammar before storing or displaying.
-- Useful for survey responses and free-text form fields where the raw
-- text is messy but the meaning is clear.
SELECT
    feedback_id,
    ai_fix_grammar(raw_feedback) AS cleaned_feedback
FROM main_prod.retail.bronze_feedback
WHERE raw_feedback IS NOT NULL;

-- ai_similarity: semantic distance between two strings, returned as
-- a double between 0 (completely unrelated) and 1 (semantically identical).
SELECT
    product_a.product_name,
    product_b.product_name,
    ai_similarity(product_a.description, product_b.description) AS sim
FROM main_prod.retail.dim_product product_a
JOIN main_prod.retail.dim_product product_b
    ON product_a.category = product_b.category
   AND product_a.product_id < product_b.product_id
WHERE ai_similarity(product_a.description, product_b.description) > 0.85
ORDER BY sim DESC;
-- Returns candidate duplicate products within the same category.
