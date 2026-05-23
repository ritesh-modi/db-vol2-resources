-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 44, Listing 44.17 - Confirm the swap took effect: the inference table's model_name
--
 

-- Confirm the swap took effect: the inference table's model_name
-- column should flip from the old value to the new one at the deploy
-- timestamp. Any old-model rows after the deploy are a red flag.

SELECT
    model_name,
    count(*)              AS calls,
    min(request_time)     AS first_seen,
    max(request_time)     AS last_seen
FROM main_prod.retail_ops.retail_summariser_inference_payload
WHERE request_time >= current_timestamp() - INTERVAL 2 HOURS
GROUP BY model_name
ORDER BY first_seen;

-- Expected output shape:
-- model_name                                | calls | first_seen | last_seen
-- external://anthropic/claude-sonnet-4-6   |   812 | 2026-04-22 | 2026-04-22 13:42
-- system.ai.gemini_3_1_flash_lite          |   934 | 2026-04-22 | 2026-04-22 15:30
