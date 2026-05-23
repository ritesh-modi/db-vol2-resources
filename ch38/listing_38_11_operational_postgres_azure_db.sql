-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 38, Listing 38.11 - The operational Postgres (Azure DB for PostgreSQL) holds orders
--
 

-- The operational Postgres (Azure DB for PostgreSQL) holds orders
-- that are IN PROGRESS: placed but not yet fulfilled. The dashboard
-- wants a "Live orders in flight" tile that updates in near real time.
-- We do not want to copy this into the lakehouse (too volatile); we
-- federate instead.

CREATE CONNECTION ops_postgres_prod
    TYPE POSTGRESQL
    OPTIONS (
        host     'retail-ops.postgres.database.azure.com',
        port     '5432',
        user     secret('retail_secrets', 'pg_federation_user'),
        password secret('retail_secrets', 'pg_federation_password')
    );

CREATE FOREIGN CATALOG pg_orders_live
    USING CONNECTION ops_postgres_prod
    OPTIONS (database 'orders_live');

-- The tile SQL:
SELECT region_id, COUNT(*) AS in_flight_count
FROM pg_orders_live.public.orders_in_progress
WHERE placed_at >= NOW() - INTERVAL '2 hours'
GROUP BY region_id;
-- ~200 rows returned; filter pushes down; query finishes in 400 ms.
