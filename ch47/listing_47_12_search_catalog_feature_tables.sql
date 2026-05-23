-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 47, Listing 47.12 - Search the catalog for feature tables by tag or keyword.
--
 

-- Search the catalog for feature tables by tag or keyword.
-- The exact same queries the data engineering team uses on regular tables.

-- Every feature table in the retail schema.
SHOW TABLES IN main_prod.retail
    LIKE '*features*';

-- Feature tables owned by the retail-mlops team.
SELECT catalog_name, schema_name, table_name,
       tag_name, tag_value
FROM system.information_schema.table_tags
WHERE tag_name = 'owner'
  AND tag_value = 'retail-mlops';

-- Columns named 'spend' anywhere in the catalog.
SELECT table_catalog, table_schema, table_name, column_name, comment
FROM system.information_schema.columns
WHERE column_name LIKE 'spend%'
  AND table_catalog = 'main_prod';
