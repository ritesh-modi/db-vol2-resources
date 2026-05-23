"""
Chapter 51, Listing 51.2 - Create a Classification Agent Brick from the seed table.

Extracted from the chapter generator script.

NOTE on the real Agent Bricks SDK (verified against databricks-sdk 0.110.0):

The chapter's earlier draft imported `from databricks.agents import
AgentBricks` and called `ab.create(template="classification", ...)`. That
class does not exist:

  * `databricks.agents` IS a real module, but it exposes the MLflow agents
    deploy/review surface (`deploy`, `get_deployments`, `enable_trace_reviews`,
    `set_review_instructions`, `set_permissions`) — not Agent Bricks.
  * The Agent Bricks API lives at `w.agent_bricks.*` and exposes only six
    methods: `create_custom_llm`, `get_custom_llm`, `update_custom_llm`,
    `delete_custom_llm`, `start_optimize`, `cancel_optimize`.
  * There is no `template=` parameter and no per-brick-type API. The brick's
    behavior (classification, extraction, summarization, etc.) is encoded
    in the natural-language `instructions` string + the shape of the
    `datasets`. The tuning loop is the same for all task types.

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-sdk

NOTE: Agent Bricks is a Databricks preview feature. If the workspace does
not have the preview enabled, `create_custom_llm` raises NotFound with
`Agent Bricks preview is not enabled.`
"""

from _setup_chapter import bootstrap
bootstrap()


# Create a Classification Agent Brick from the seed table.
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.agentbricks import Dataset, Table

w = WorkspaceClient()

brick = w.agent_bricks.create_custom_llm(
    name="retail-sentiment-classifier",
    # Instructions encode the task. There is no `template=` param —
    # classification vs extraction vs summarization all live here.
    instructions=(
        "You are a retail review classifier. Given a customer review, "
        "respond with exactly one of these labels: 'positive', 'negative', "
        "'neutral', or 'escalation'. The 'escalation' label is reserved "
        "for reviews that demand immediate intervention (e.g., missing "
        "packages, explicit refund demands, manager-escalation requests). "
        "Reply with the single label word only — no punctuation, no "
        "explanation."
    ),
    datasets=[
        # The seed table; `request_col` is the input text, `response_col`
        # is the ground-truth label. Multiple datasets can be passed; the
        # platform mixes them for training + held-out evaluation.
        Dataset(table=Table(
            table_path   = "main_prod.retail.sentiment_seed",
            request_col  = "review_text",
            response_col = "label",
        )),
    ],
    guidelines=[
        "Use 'neutral' only for reviews that are factually descriptive "
        "with no strong sentiment.",
        "Only use 'escalation' when the customer explicitly demands "
        "intervention (missing item, refund demand, escalation request).",
        "Never invent a fifth label; if the review doesn't fit one of the "
        "four, default to 'neutral'.",
    ],
)

print(f"Brick created: id={brick.id}")
print(f"  endpoint_name (set after optimize): {brick.endpoint_name}")
print(f"  optimization_state:                 {brick.optimization_state}")

# To kick off the managed tuning + evaluation loop:
#   w.agent_bricks.start_optimize(name=brick.name)
# `start_optimize` returns immediately; poll `w.agent_bricks.get_custom_llm(name)`
# and watch `optimization_state` go CREATED → PENDING → RUNNING → COMPLETED.
# After COMPLETED, `endpoint_name` is populated and you can query the brick
# via `w.serving_endpoints.query(name=brick.endpoint_name, ...)`.
