-- DEPLOY WITH: run in a DBSQL editor (Databricks SQL workspace) against your warehouse
--
-- Chapter 52, Listing 52.10 - Query the inference table to debug a turn.
--
-- The supervisor is deployed with auto_capture_config; each turn lands
-- in <catalog>.<schema>.<endpoint>_payload_request_logs. The assistant
-- message's trace JSON lives in response.choices[0].message.trace.
-- For the supervisor deployed as `retail-support`, the table is
-- `main.retail_ops.retail_support_payload_request_logs`.


-- 1) The slowest turns yesterday.
SELECT
    request_id,
    timestamp_ms,
    execution_duration_ms,
    request:choices[0]:message:content                AS user_turn,
    response:choices[0]:message:content               AS assistant_answer,
    response:choices[0]:message:trace                 AS trace
FROM main.retail_ops.retail_support_payload_request_logs
WHERE date(from_unixtime(timestamp_ms / 1000)) = current_date() - INTERVAL 1 DAY
ORDER BY execution_duration_ms DESC
LIMIT 20;

-- 2) For a specific problematic turn, which children were called and
--    with what latency? The trace column is the MLflow ResponsesAgent
--    trace serialised as JSON. Use the `:` operator on Databricks SQL
--    to walk into the spans array.
SELECT
    request_id,
    span.name                                         AS span_name,
    span.span_type                                    AS span_type,
    (span.end_time_unix_nano - span.start_time_unix_nano) / 1e6 AS duration_ms,
    span.attributes                                   AS attrs,
    span.status:status_code::STRING                   AS status
FROM main.retail_ops.retail_support_payload_request_logs
LATERAL VIEW EXPLODE(
    from_json(response:choices[0]:message:trace, 'array<struct<...>>')
) trace_view AS span
WHERE request_id = 't_abc123'
ORDER BY span.start_time_unix_nano;

-- 3) Routing-regression check: fraction of turns where the supervisor
--    called the same child twice in a row (a sign of a loop).
WITH per_request_children AS (
    SELECT
        request_id,
        timestamp_ms,
        array_distinct(transform(
            from_json(response:choices[0]:message:trace,
                      'array<struct<name:string, span_type:string>>'),
            x -> x.name
        )) AS distinct_child_calls,
        size(transform(
            from_json(response:choices[0]:message:trace,
                      'array<struct<name:string, span_type:string>>'),
            x -> x.name
        )) AS total_child_calls
    FROM main.retail_ops.retail_support_payload_request_logs
    WHERE date(from_unixtime(timestamp_ms / 1000)) >= current_date() - INTERVAL 1 DAY
)
SELECT
    date_trunc('HOUR', from_unixtime(timestamp_ms / 1000)) AS hour,
    avg(CASE WHEN size(distinct_child_calls) < total_child_calls THEN 1.0 ELSE 0.0 END) AS repeat_rate
FROM per_request_children
GROUP BY hour
ORDER BY hour;

-- For ad-hoc trace inspection, the Python API is preferred over SQL:
--     mlflow.tracing.get_trace(trace_id="t_abc123")
-- which returns a structured Trace object with .spans / .info / .data
-- attributes, easier to walk than the JSON in the inference table.
