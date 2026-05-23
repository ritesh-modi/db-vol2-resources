"""
Chapter 52, Listing 52.7 - A deterministic child agent for refund
processing.

The deterministic business logic lives in a Unity Catalog function:
typed parameters, typed return, runs inside the warehouse (no LLM
cost), gets auth-passthrough automatically, and shows up in the
supervisor as just another tool via UCFunctionToolkit.
"""

# ---------------------------------------------------------------------------
# 1) SQL: register the refund-processing function in UC.
# ---------------------------------------------------------------------------
"""
-- Run in a DBSQL editor or via spark.sql(...).

CREATE OR REPLACE FUNCTION main.retail.process_refund(
    order_id STRING,
    reason   STRING
)
RETURNS STRUCT<
    approved:  BOOLEAN,
    refund_id: STRING,
    message:   STRING
>
LANGUAGE SQL
COMMENT 'Process a refund. Requires order_id and reason. Returns approval decision and refund_id if approved.'
RETURN (
    WITH order_row AS (
        SELECT id, total, is_refund_eligible
        FROM main.retail.orders
        WHERE id = process_refund.order_id
    ),
    decision AS (
        SELECT
            CASE
                WHEN o.id IS NULL                  THEN named_struct(
                    'approved',  FALSE,
                    'refund_id', NULL,
                    'message',   format_string('Order %s not found.', process_refund.order_id)
                )
                WHEN NOT o.is_refund_eligible      THEN named_struct(
                    'approved',  FALSE,
                    'refund_id', NULL,
                    'message',   'This order is past the refund window.'
                )
                ELSE named_struct(
                    'approved',  TRUE,
                    'refund_id', uuid(),
                    'message',   format_string('Refund of %s processed.', cast(o.total AS STRING))
                )
            END AS result
        FROM order_row o
        UNION ALL
        SELECT named_struct(
            'approved', FALSE, 'refund_id', NULL,
            'message', format_string('Order %s not found.', process_refund.order_id)
        )
        WHERE NOT EXISTS (SELECT 1 FROM order_row)
    )
    SELECT result FROM decision LIMIT 1
);
"""

# ---------------------------------------------------------------------------
# 2) Python: surface it to the supervisor via UCFunctionToolkit.
# ---------------------------------------------------------------------------
from databricks_langchain import UCFunctionToolkit, set_uc_function_client
from databricks_langchain import DatabricksFunctionClient

set_uc_function_client(DatabricksFunctionClient())

refund_toolkit = UCFunctionToolkit(
    function_names=["main.retail.process_refund"],
)

# refund_toolkit.tools[0] is now a langchain_core.tools.BaseTool whose:
#   .name         == "main__retail__process_refund"  (UC name, dots → __)
#   .description  == the COMMENT clause above
#   .args         == {"order_id": str, "reason": str} inferred from UC signature
#   .invoke({...}) executes the UC function and returns the STRUCT as a dict

# Use it inside the supervisor: just add it to the tool list the LLM
# can see, alongside the GenieAgent / vector-search / MCP tools.
