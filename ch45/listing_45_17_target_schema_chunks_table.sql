-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 45, Listing 45.17 - The target schema for a chunks table that feeds a delta-sync index.
--
 

-- The target schema for a chunks table that feeds a delta-sync index.
-- Every one of these columns pays its way in the RAG pipeline.

CREATE TABLE main_prod.retail.policy_chunks (
    chunk_id          STRING   NOT NULL,          -- primary key
    source_doc        STRING   NOT NULL,          -- 'returns_policy.md'
    source_uri        STRING,                     -- 'abfss://docs@.../policies/returns.md'
    heading_path      STRING,                     -- 'Returns > Electronics > Damaged'
    chunk_idx         INT,                        -- position in the document
    chunk_text        STRING   NOT NULL,          -- the actual content
    token_count       INT,                        -- for cost forecasting
    category          STRING,                     -- 'electronics', 'apparel', ...
    locale            STRING,                     -- 'en-IN', 'en-US'
    access_tags       ARRAY<STRING>,              -- ['public', 'internal-only']
    last_updated      TIMESTAMP,                  -- for freshness filters
    status            STRING                      -- 'live', 'deprecated'
)
TBLPROPERTIES (
    delta.enableChangeDataFeed = true
);
