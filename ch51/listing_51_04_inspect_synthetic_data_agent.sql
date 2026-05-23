-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 51, Listing 51.4 - Inspect the synthetic data Agent Bricks generated for the Brick.
--
 

-- Inspect the synthetic data Agent Bricks generated for the Brick.
-- The platform writes it to a UC table under the Brick's workspace.

SELECT
    derived_from_seed_id,
    synthetic_text,
    label,
    generation_reason        -- 'paraphrase', 'balance_class', 'edge_case'
FROM main_prod.agent_bricks.retail_sentiment_classifier_synth
WHERE label = 'neutral'      -- the weakest class from the eval report
ORDER BY random()
LIMIT 20;

-- Compare the size of the seed to the synthetic expansion.
SELECT
    kind,
    count(*) AS rows_per_class
FROM (
    SELECT label, 'seed' AS kind
    FROM main_prod.retail.sentiment_seed
    UNION ALL
    SELECT label, 'synthetic' AS kind
    FROM main_prod.agent_bricks.retail_sentiment_classifier_synth
)
GROUP BY label, kind
ORDER BY label, kind;
-- Typical result:
-- positive   seed=65      synth=650
-- negative   seed=55      synth=550
-- neutral    seed=42      synth=420
-- escalation seed=38      synth=380
