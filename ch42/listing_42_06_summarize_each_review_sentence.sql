-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.6 - Summarize each review in one sentence for an executive dashboard.
--
 

-- Summarize each review in one sentence for an executive dashboard.
SELECT
    review_id,
    ai_gen(
        'Summarize this customer review in one sentence, '
        'from the customer perspective: ' || review_text
    ) AS summary
FROM main_prod.retail.gold_reviews
WHERE review_date = CURRENT_DATE() - INTERVAL 1 DAY;

-- Generate a draft reply the service team can edit before sending.
SELECT
    review_id,
    ai_gen(
        'Draft a polite 3-line reply to this customer review. '
        'Acknowledge their frustration, explain the next step, and thank them. '
        'Do not promise a refund unless the review says one was requested. '
        'Review: ' || review_text
    ) AS draft_reply
FROM main_prod.retail.gold_reviews
WHERE sentiment_label = 'negative'
  AND response_sent IS NULL;

-- Specify the model explicitly when you need a larger context window.
SELECT
    contract_id,
    ai_gen(
        'Summarize the termination clauses in this contract in 3 bullets: '
        || full_text,
        model => 'databricks-meta-llama-3-3-70b-instruct'
    ) AS summary
FROM main_prod.retail.contracts_parsed;
