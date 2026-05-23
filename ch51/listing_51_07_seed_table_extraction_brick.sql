-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 51, Listing 51.7 - Seed table for the Extraction Brick. The extracted_json column
--
 

-- Seed table for the Extraction Brick. The extracted_json column
-- carries the hand-labeled structured output.

CREATE TABLE main_prod.retail.review_extraction_seed (
    review_text    STRING NOT NULL,
    extracted_json STRING NOT NULL       -- JSON matching the schema
);

INSERT INTO main_prod.retail.review_extraction_seed VALUES
  ('The Sony WH-1000 headphones (SKU A-1234) arrived broken. Want a refund.',
   '{"product_mentioned": "Sony WH-1000 headphones", "sku": "A-1234", '
   || '"issue_type": "damaged", "severity": 4, "refund_requested": true}'),
  ('Great product, shipped on time!',
   '{"product_mentioned": null, "sku": null, "issue_type": "no_issue", '
   || '"severity": 1, "refund_requested": false}'),
  ('I ordered the blue shirt but received the red one.',
   '{"product_mentioned": "blue shirt", "sku": null, "issue_type": '
   || '"wrong_item", "severity": 3, "refund_requested": false}'),
  -- ... more
  ;
