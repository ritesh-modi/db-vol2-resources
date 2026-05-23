-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 45, Listing 45.24 - The target schema for a RAG eval set. Grows over time as edge cases
--
 

-- The target schema for a RAG eval set. Grows over time as edge cases
-- surface in production.

CREATE TABLE main_prod.retail_eval.rag_eval_set (
    question_id       STRING NOT NULL,
    question          STRING NOT NULL,          -- user-style phrasing
    expected_answer   STRING NOT NULL,          -- human-written, 1-3 sentences
    supporting_chunks ARRAY<STRING> NOT NULL,   -- chunk_ids containing evidence
    difficulty        STRING,                   -- 'easy', 'medium', 'hard'
    category          STRING,                   -- 'returns', 'shipping', 'warranty'
    must_refuse       BOOLEAN DEFAULT FALSE,    -- TRUE for questions the system should decline
    added_at          TIMESTAMP,
    reviewed_by       STRING                    -- human labeller identity
);

-- Seed rows look like this:
INSERT INTO main_prod.retail_eval.rag_eval_set VALUES
    ('q_0001',
     'Can I return opened headphones after 2 weeks?',
     'No. Electronics returns are accepted only within 14 days, and opened electronics are final sale.',
     ARRAY('policy:returns:chunk_04', 'policy:returns:chunk_05'),
     'medium',
     'returns',
     false,
     current_timestamp(),
     'alice'),
    ('q_0002',
     'What is the capital of Japan?',
     'The provided documents do not answer that question.',
     ARRAY(),
     'easy',
     'refusal',
     true,                        -- the system MUST refuse this
     current_timestamp(),
     'alice');
