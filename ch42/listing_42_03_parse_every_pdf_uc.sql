-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 42, Listing 42.3 - Parse every PDF in a UC Volume and return structured rows.
--
-- The chapter's original draft used `FROM AI_PARSE_DOCUMENT(volume_path => ..., file_pattern => ...)`
-- as a table-valued function. That form does not exist — `ai_parse_document`
-- is a **scalar** function returning VARIANT. The real shipping pattern:
--   1. read each binary file with `READ_FILES(..., format => 'binaryFile')`
--   2. apply `ai_parse_document(content)` per row to get a VARIANT document
--   3. LATERAL VIEW POSEXPLODE the `document.elements` array to get one row
--      per parsed element (paragraph, heading, table cell, etc.)

WITH parsed AS (
    SELECT
        file_path,
        ai_parse_document(content) AS parsed   -- VARIANT
    FROM READ_FILES(
        '/Volumes/main_prod/retail/contracts/',
        format         => 'binaryFile',
        pathGlobFilter => '*.pdf'
    )
)
SELECT
    p.file_path,
    elem:metadata:page_number::INT     AS page_number,
    elem_idx                           AS paragraph_number,
    elem:content::STRING               AS text,
    elem:metadata:bbox                 AS bounding_box
FROM parsed p
LATERAL VIEW POSEXPLODE(p.parsed:document:elements) AS elem_idx, elem
WHERE elem:content IS NOT NULL
ORDER BY p.file_path, page_number, paragraph_number;

-- Pair it with ai_extract to pull structured fields per contract.
-- Aggregate back to one row per file before extraction.
WITH parsed AS (
    SELECT file_path, ai_parse_document(content) AS parsed
    FROM READ_FILES(
        '/Volumes/main_prod/retail/contracts/',
        format         => 'binaryFile',
        pathGlobFilter => '*.pdf'
    )
),
contract_text AS (
    SELECT
        p.file_path AS contract_id,
        ARRAY_JOIN(
            TRANSFORM(p.parsed:document:elements, x -> x:content::STRING),
            ' '
        ) AS full_text
    FROM parsed p
)
SELECT
    contract_id,
    ai_extract(
        full_text,
        '["contract_value", "effective_date", "counterparty", "termination_clause"]'
    ) AS extracted
FROM contract_text;
