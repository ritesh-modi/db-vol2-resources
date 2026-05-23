-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 46, Listing 46.5 - A registered model is a UC object. GRANTs work the same as on tables.
--
 

-- A registered model is a UC object. GRANTs work the same as on tables —
-- with one twist: at the per-object level, UC registered models share the
-- `FUNCTION` securable type (registered models are stored as functions
-- internally). The schema-level privilege keeps its `MODEL` keyword.
--
-- Verified on Databricks SQL:
--   GRANT CREATE MODEL ON SCHEMA <schema>   → ✓ parses + works
--   GRANT EXECUTE ON MODEL <name>           → ✗ PARSE_SYNTAX_ERROR
--   GRANT EXECUTE ON FUNCTION <name>        → ✓ parses + works
--   GRANT APPLY TAG, MANAGE ON FUNCTION <n> → ✓ parses + works

CREATE CATALOG IF NOT EXISTS main_prod;
CREATE SCHEMA  IF NOT EXISTS main_prod.retail;

-- Grant the training pipeline the ability to register new versions.
-- (Schema-level uses the `MODEL` keyword.)
GRANT CREATE MODEL ON SCHEMA main_prod.retail
    TO `retail-training-sp@contoso.onmicrosoft.com`;

-- Grant Model Serving's SP read on the specific model to load versions.
-- (Object-level uses `FUNCTION`, not `MODEL`.)
GRANT EXECUTE ON FUNCTION main_prod.retail.recommender_model
    TO `model-serving-sp@contoso.onmicrosoft.com`;

-- Grant the MLOps team the ability to change aliases (i.e., promote).
GRANT APPLY TAG, MANAGE ON FUNCTION main_prod.retail.recommender_model
    TO `retail-mlops-sp@contoso.onmicrosoft.com`;
