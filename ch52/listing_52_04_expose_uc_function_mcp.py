"""
Chapter 52, Listing 52.4 - Expose a UC function as a callable tool for
the supervisor.

Unity Catalog functions (plain SQL `CREATE FUNCTION`) plus
`databricks_langchain.UCFunctionToolkit` surface UC functions as
LangChain `BaseTool` instances. The toolkit handles discovery, schema
introspection, and the auth-passthrough wiring.
"""

# ---------------------------------------------------------------------------
# 1) Register the UC function (run once, in SQL).
#
# ---------------------------------------------------------------------------
"""
-- Run via DBSQL warehouse, or `spark.sql(...)` from a notebook.

CREATE OR REPLACE FUNCTION main.retail.get_customer_tenure_days(
    customer_id STRING
)
RETURNS INT
LANGUAGE SQL
COMMENT 'Return how many days a customer has been with Contoso Retail since their first order.'
RETURN (
    SELECT datediff(current_date(), min(order_date)) AS tenure_days
    FROM main.retail.orders
    WHERE main.retail.orders.customer_id = customer_id
);
"""

# ---------------------------------------------------------------------------
# 2) Wrap the UC function as a LangChain tool.
# ---------------------------------------------------------------------------
from databricks_langchain import UCFunctionToolkit, set_uc_function_client
from databricks_langchain import DatabricksFunctionClient

# Point the toolkit at the workspace's UC function client.
set_uc_function_client(DatabricksFunctionClient())

toolkit = UCFunctionToolkit(
    function_names=[
        "main.retail.get_customer_tenure_days",
    ],
)

# `toolkit.tools` is a list of langchain_core.tools.BaseTool instances.
# Each tool carries the function's UC name, the description from the
# COMMENT clause, an inferred JSON-schema input spec, and a callable
# that executes the UC function via the Databricks SQL Statement
# Execution API (with auth passthrough).
tools = toolkit.tools

# Sanity-check the discovered tool.
for t in tools:
    print(f"  {t.name}: {t.description}")
    print(f"    args_schema: {t.args}")

# To call the tool from agent code:
result = tools[0].invoke({"customer_id": "cust_00421"})
print(f"tenure days: {result}")
