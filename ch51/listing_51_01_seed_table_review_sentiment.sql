-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 51, Listing 51.1 - The seed table for a review-sentiment Classification Brick.
--
 

-- The seed table for a review-sentiment Classification Brick.
-- Two columns exactly. More rows across more classes = better synthetic
-- expansion later. Aim for 50+ per class, 200+ total.

CREATE TABLE main_prod.retail.sentiment_seed (
    review_text STRING NOT NULL,
    label       STRING NOT NULL       -- one of: positive, negative, neutral, escalation
);

INSERT INTO main_prod.retail.sentiment_seed VALUES
  ('Arrived on time and works great; exactly as described.',                 'positive'),
  ('Package was damaged; two items missing from my order.',                   'negative'),
  ('It is fine. Nothing special either way.',                                 'neutral'),
  ('My third delivery this week has arrived broken. I want a refund NOW.',    'escalation'),
  ('Five stars; will buy again.',                                             'positive'),
  -- ... 195 more rows
  ;
