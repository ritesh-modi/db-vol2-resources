-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 41, Listing 41.2 - The five-minute grounding upgrade: comment every important column.
--
 

-- The five-minute grounding upgrade: comment every important column.
-- (Real `gold_orders` schema uses `status`, not `order_status`. A separate
-- `is_test_order` column is not part of the seeded schema; if your retail
-- tables carry one, uncomment the matching ALTER below.)
ALTER TABLE main_prod.retail.gold_orders
    ALTER COLUMN customer_id COMMENT
        'Unique customer identifier. Joins to dim_customer.customer_id.';
ALTER TABLE main_prod.retail.gold_orders
    ALTER COLUMN region_id   COMMENT
        'Region the order shipped to. Joins to dim_region.region_id.';
ALTER TABLE main_prod.retail.gold_orders
    ALTER COLUMN order_date  COMMENT
        'Date the order was placed (UTC). Primary time dimension.';
ALTER TABLE main_prod.retail.gold_orders
    ALTER COLUMN status COMMENT
        'Lifecycle: placed, shipped, delivered, returned, cancelled.';
-- ALTER TABLE main_prod.retail.gold_orders
--     ALTER COLUMN is_test_order COMMENT
--         'TRUE for synthetic rows used in QA; exclude from reports.';

-- Declare the foreign keys so Genie can follow relationships.
-- PREREQUISITE: each REFERENCES target column must already carry a PRIMARY KEY
-- (or UNIQUE) constraint. UC enforces this at FK creation time with
-- UC_REFERENTIAL_CONSTRAINT_DOES_NOT_EXIST. Add the PKs first if they aren't
-- already in place.
ALTER TABLE main_prod.retail.dim_customer
    ADD CONSTRAINT pk_dim_customer PRIMARY KEY (customer_id);
ALTER TABLE main_prod.retail.dim_region
    ADD CONSTRAINT pk_dim_region   PRIMARY KEY (region_id);

ALTER TABLE main_prod.retail.gold_orders
    ADD CONSTRAINT fk_customer FOREIGN KEY (customer_id)
        REFERENCES main_prod.retail.dim_customer (customer_id);
ALTER TABLE main_prod.retail.gold_orders
    ADD CONSTRAINT fk_region   FOREIGN KEY (region_id)
        REFERENCES main_prod.retail.dim_region (region_id);
