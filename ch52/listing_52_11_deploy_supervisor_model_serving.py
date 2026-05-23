"""
Chapter 52, Listing 52.11 - Log, register, and deploy the supervisor.

Three-step pipeline:
  1. `mlflow.langchain.log_model(...)` captures the supervisor code
     as an MLflow model, declaring every Databricks resource it needs
     (Genie space, vector index, UC functions, foundation-model
     endpoints) via `resources=[...]` for automatic auth-passthrough.
  2. `mlflow.register_model(...)` registers the logged model into
     Unity Catalog at `<catalog>.<schema>.<name>`.
  3. `databricks.agents.deploy(...)` creates the Model Serving
     endpoint, provisioning the AI Gateway, inference-table
     auto-capture, and review-app surface in one call.
"""

import mlflow
from mlflow.models.resources import (
    DatabricksServingEndpoint,
    DatabricksGenieSpace,
    DatabricksFunction,
    DatabricksVectorSearchIndex,
    DatabricksTable,
    DatabricksApp,
)
import databricks.agents


# ---------------------------------------------------------------------------
# 1) Log the supervisor as an MLflow LangChain model.
# ---------------------------------------------------------------------------
mlflow.set_tracking_uri("databricks")
mlflow.set_registry_uri("databricks-uc")

# Point at the file that constructs the LangGraph supervisor.
agent_code_path = "/Workspace/Users/your.name/listing_52_02_supervisor_with_children.py"

input_example = {
    "messages": [
        {"role": "user", "content": "What is the status of order A-1234?"}
    ]
}

# Every Databricks resource the supervisor touches at request time MUST
# be declared here, otherwise the deployed endpoint hits PERMISSION_DENIED
# on first invocation. This is the real automatic-auth-passthrough mechanism.
resources = [
    # Foundation-model endpoint the supervisor LLM uses
    DatabricksServingEndpoint(endpoint_name="databricks-claude-sonnet-4-5"),
    # Agent-Brick endpoints the children call
    DatabricksServingEndpoint(endpoint_name="retail-intent-classifier"),
    DatabricksServingEndpoint(endpoint_name="retail-refund-extractor"),
    # Genie space
    DatabricksGenieSpace(genie_space_id="01ef1234567890abcdef"),
    # UC functions exposed as tools
    DatabricksFunction(function_name="main.retail.get_customer_tenure_days"),
    DatabricksFunction(function_name="main.retail.process_refund"),
    # The underlying tables the UC functions read — declared so the
    # auth-passthrough is end-to-end visible in the deployment audit.
    DatabricksTable(table_name="main.retail.orders"),
    DatabricksTable(table_name="main.retail.refunds"),
]

with mlflow.start_run(run_name="retail_supervisor"):
    logged = mlflow.langchain.log_model(
        lc_model=agent_code_path,         # code-as-model path
        artifact_path="agent",
        input_example=input_example,
        example_no_conversion=True,
        resources=resources,
    )

print(f"Model URI: {logged.model_uri}")

# ---------------------------------------------------------------------------
# 2) Register to Unity Catalog.
# ---------------------------------------------------------------------------
UC_NAME = "main.retail_ops.retail_support_assistant"
uc_info = mlflow.register_model(model_uri=logged.model_uri, name=UC_NAME)
print(f"Registered: {UC_NAME} version {uc_info.version}")

# ---------------------------------------------------------------------------
# 3) Deploy to Model Serving.
# ---------------------------------------------------------------------------
# The real top-level function. Real kwargs (verified via inspect.signature):
#   deploy(model_name, model_version, scale_to_zero=False,
#          environment_vars=None, instance_profile_arn=None, tags=None,
#          workload_size='Small', endpoint_name=None,
#          budget_policy_id=None, description=None,
#          deploy_feedback_model=False, usage_policy_id=None) -> Deployment
#
# Note: `scale_to_zero` (not `scale_to_zero_enabled`); no
# `ai_gateway_config` or `auto_capture_config` kwargs — the deploy()
# call wires those up automatically. To tune concurrency or AI Gateway
# after deploy, use `databricks.sdk.WorkspaceClient().serving_endpoints.update_config(...)`.

deployment = databricks.agents.deploy(
    model_name=UC_NAME,
    model_version=int(uc_info.version),
    endpoint_name="retail-support",
    scale_to_zero=False,
    workload_size="Small",
    tags={"product": "retail-support", "owner": "retail-mlops"},
)

print(f"Endpoint: {deployment.endpoint_url}")
print(f"Review app: {deployment.review_app_url}")
