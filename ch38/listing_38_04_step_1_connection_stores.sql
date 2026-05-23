-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 38, Listing 38.4 - Step 1: the Connection (stores credentials; use UC secret scope).
--
 

-- Step 1: the Connection (stores credentials; use UC secret scope).
CREATE CONNECTION snowflake_prod
    TYPE SNOWFLAKE
    OPTIONS (
        host     'acme.snowflakecomputing.com',
        port     '443',
        user     secret('snowflake_secrets', 'federation_user'),
        password secret('snowflake_secrets', 'federation_password'),
        sfWarehouse 'ACME_QUERY_WH',
        sfRole      'DATABRICKS_FEDERATION'
    );

-- Step 2: the foreign catalog, maps the whole Snowflake database.
CREATE FOREIGN CATALOG snowflake_customers
    USING CONNECTION snowflake_prod
    OPTIONS (database 'CUSTOMER_MASTER');

-- Done. Now query Snowflake tables as if they were UC tables.
SELECT *
FROM snowflake_customers.public.customer_master
WHERE country_code = 'DE'
LIMIT 10;
