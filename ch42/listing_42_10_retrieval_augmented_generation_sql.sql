-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.10 - Retrieval-augmented generation in one SQL query.
--
 

-- Retrieval-augmented generation in one SQL query.
-- Step 1: vector_search pulls the top 5 product-doc passages.
-- Step 2: ai_gen uses those passages as grounding for a generated answer.

WITH context_passages AS (
    SELECT STRING_AGG(r.passage_text, '\n---\n') AS context
    FROM (
        SELECT passage_text, score
        FROM VECTOR_SEARCH(
            index => 'main_prod.retail.product_docs_vs',
            query => 'How do I reset the wireless headphones?',
            num_results => 5
        )
        ORDER BY score DESC
    ) r
)
SELECT ai_gen(
    'Answer the question using only the context below. '
    'If the context does not contain the answer, say so. \n\n'
    'Context: ' || context || '\n\n'
    'Question: How do I reset the wireless headphones?'
) AS grounded_answer
FROM context_passages;
