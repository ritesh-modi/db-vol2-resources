-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 45, Listing 45.13 - Grant the retrieval app read access to the index.
--
 

-- Grant the retrieval app read access to the index.
GRANT SELECT ON VECTOR SEARCH INDEX main_prod.retail.policy_chunks_idx
    TO `retail-app-sp@contoso.onmicrosoft.com`;

-- The pipeline that loads the source table needs USE on the table
-- and MODIFY_METADATA on the index (for delta-sync resync triggers).
GRANT USE ON TABLE main_prod.retail.policy_chunks
    TO `retail-ingestion-sp@contoso.onmicrosoft.com`;

GRANT MODIFY_METADATA ON VECTOR SEARCH INDEX main_prod.retail.policy_chunks_idx
    TO `retail-ingestion-sp@contoso.onmicrosoft.com`;

-- Platform team keeps ownership and the ability to drop/reshape.
ALTER VECTOR SEARCH INDEX main_prod.retail.policy_chunks_idx
    OWNER TO `platform-mlops-sp@contoso.onmicrosoft.com`;
