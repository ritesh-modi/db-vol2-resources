# Chapter 52 — Extracted Code Listings (v4) — Multi-Agent / Supervisor

Chapter 52 builds a retail support assistant using a LangGraph supervisor
that routes to Genie agents, UC-function tools, MCP-hosted tools, and
serving-endpoint specialists. Logging via `mlflow.langchain.log_model`,
registration into Unity Catalog, and deployment via
`databricks.agents.deploy(...)`.

| Listing | File | Type | Description |
|---|---|---|---|
| 52.1 | `listing_52_01_supervisor_s_prompt_shape.py` | python | The supervisor's system prompt as a string constant. |
| 52.2 | `listing_52_02_registering_children_each_has.py` | python | Build the supervisor + children via LangGraph `StateGraph`. |
| 52.3 | `listing_52_03_shape_mcp_tool_catalog.json` | json | Shape of an MCP tool catalog. |
| 52.4 | `listing_52_04_expose_uc_function_mcp.py` | python | UC function + `UCFunctionToolkit` as a supervisor-callable tool. |
| 52.5 | `listing_52_05_testing_supervisor_s_routing.py` | python | Offline routing test against the compiled LangGraph. |
| 52.6 | `listing_52_06_declare_failure_policies_child.py` | python | Failure policies via LangGraph conditional edges + `Runnable.with_fallbacks`. |
| 52.7 | `listing_52_07_custom_agent_refund_processing.py` | python | Deterministic refund-processing UC function. |
| 52.8 | `listing_52_08_synthetic_eval_set_table.sql` | sql | CREATE TABLE for the eval set. |
| 52.9 | `listing_52_09_run_eval_sdk_wraps.py` | python | `generate_evals_df` + `mlflow.evaluate(model_type="databricks-agent")`. |
| 52.10 | `listing_52_10_query_trace_table_debug.sql` | sql | Debug a turn via the inference table. |
| 52.11 | `listing_52_11_deploy_supervisor_model_serving.py` | python | Log + register + deploy with declared resources. |
| 52.12 | `listing_52_12_databricks_retail_support_assistant.yml` | yaml | DAB for the full deployment. |

## Running the listings

### Prerequisites

```bash
set -a && source /Users/riteshmodi/books/new_spark/sparkbook/databricks/.env && set +a
source /Users/riteshmodi/books/new_spark/sparkbook/.venv/bin/activate

pip uninstall -y pyspark pyspark-connect
pip install \
  "setuptools<70" "protobuf>=6.33,<7" \
  "databricks-connect==16.1.7" \
  databricks-langchain databricks-agents databricks-sdk \
  "langgraph>=0.2" langchain-core mlflow scikit-learn
```

### A foundation-model endpoint

Pick any available; the chapter uses `databricks-claude-sonnet-4-5`
for the supervisor LLM and `databricks-gpt-oss-120b` works equally well.

```bash
databricks api get /api/2.0/serving-endpoints \
  | python3 -c "import sys, json; [print(e['name']) for e in json.load(sys.stdin)['endpoints']]"
```

### UC functions for tools

Run the SQL in Listing 52.4 and 52.7 to register the UC functions the
supervisor invokes. The functions inherit auth-passthrough from the
endpoint's logged resources.

### Deploy the supervisor

```bash
python listing_52_11_deploy_supervisor_model_serving.py
```

The deploy step provisions the serving endpoint + the AI Gateway +
the inference-table auto-capture + the review-app surface in one call.
Cleanup with `databricks api delete /api/2.0/serving-endpoints/<name>`
when done — serving endpoints bill while they exist.

### Cleanup

```python
from mlflow.tracking import MlflowClient
MlflowClient(registry_uri="databricks-uc").delete_registered_model(
    name="main.retail_ops.retail_support_assistant"
)
```

```bash
databricks api delete /api/2.0/serving-endpoints/retail-support
```
