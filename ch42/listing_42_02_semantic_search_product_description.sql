-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.2 - Semantic search over a product-description index.
--
 

-- Semantic search over a product-description index.
-- The index must already exist; Chapter 45 covers CREATE VECTOR INDEX.

SELECT p.product_name, p.category, r.score, r.review_text
FROM VECTOR_SEARCH(
    index   => 'main_prod.retail.product_reviews_vs_index',
    query   => 'battery life problems on long trips',
    num_results => 10
) AS r
JOIN main_prod.retail.dim_product p
    ON  r.product_id = p.product_id
ORDER BY r.score DESC;

-- Hybrid search: keyword filter + semantic rank.
-- Useful when you want semantic relevance WITHIN a known category.
SELECT p.product_name, r.score, r.review_text
FROM VECTOR_SEARCH(
    index   => 'main_prod.retail.product_reviews_vs_index',
    query   => 'customers complaining about shipping',
    num_results => 20,
    filters => 'category = "electronics" AND review_date >= "2026-01-01"'
) AS r
JOIN main_prod.retail.dim_product p USING (product_id)
ORDER BY r.score DESC
LIMIT 10;
