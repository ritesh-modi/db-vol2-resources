-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 52, Listing 52.8 - The synthetic eval set table.
--
-- Synthetic rows are generated via `databricks.agents.evals.generate_evals_df(...)`
-- (see Listing 52.9); hand-curated rows can be INSERTed directly.

CREATE TABLE main_prod.retail_ops.supervisor_eval_set (
    turn_id                  STRING   NOT NULL,
    category                 STRING   NOT NULL,      -- order_status, refund, etc.
    user_message             STRING   NOT NULL,
    expected_child_calls     ARRAY<STRING>,
    expected_answer_summary  STRING,
    difficulty               STRING,                  -- easy, medium, hard
    source                   STRING                   -- "synthetic" or "production"
);
