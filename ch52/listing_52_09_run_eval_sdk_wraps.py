"""
Chapter 52, Listing 52.9 - Run the eval.

Two packages drive the evaluation:
  - `databricks.agents.evals` for generating synthetic eval rows from
    a description of the agent.
  - `mlflow.evaluate(..., model_type="databricks-agent")` for the
    Agent-Evaluation evaluator, which scores routing, retrieval,
    groundedness, and answer correctness using LLM judges.
"""

import mlflow
import pandas as pd
from databricks.agents.evals import generate_evals_df, estimate_synthetic_num_evals

# ---------------------------------------------------------------------------
# 1) (optional) Generate or augment a synthetic eval set.
# ---------------------------------------------------------------------------

# A description of the agent that the eval-generator uses to produce
# realistic turns + expected outcomes.
agent_description = (
    "A retail customer-support assistant that routes user questions "
    "to specialists for sales/orders queries, refund extraction, "
    "shipping status, and refund processing."
)

# A small docs DataFrame (content + doc_uri) used to ground the
# synthetic-eval generator. For a routing-only test you can pass an
# empty docs DF and rely on the agent_description + question_guidelines.
docs_df = pd.DataFrame({
    "content":  ["Refunds can be requested within 30 days of delivery for full price items."],
    "doc_uri":  ["s3://contoso-policy/refunds.md"],
})

# Pre-flight estimate so you know how many evals will land.
n = estimate_synthetic_num_evals(
    docs=docs_df,
    eval_per_x_tokens=1000,   # 1 eval per ~1000 input tokens of docs
)
print(f"Estimated synthetic evals: {n}")

evals_df = generate_evals_df(
    docs=docs_df,
    num_evals=10,
    agent_description=agent_description,
    question_guidelines=(
        "Mix of: explicit order-status questions, ambiguous complaints, "
        "explicit refund requests, refund-aggregate analytics questions, "
        "and out-of-scope questions the agent should refuse."
    ),
)
print(evals_df.head())

# ---------------------------------------------------------------------------
# 2) Run mlflow.evaluate with the Databricks Agent Evaluation evaluator.
# ---------------------------------------------------------------------------

# Load the supervisor LangGraph. The agent function below takes the
# eval-row's input and returns the agent's output in the format the
# evaluator expects.
from listing_52_02_registering_children_each_has import retail_supervisor
from langchain_core.messages import HumanMessage

def agent_fn(input_data: dict) -> dict:
    final_state = retail_supervisor.invoke({
        "messages": [HumanMessage(content=input_data["messages"][-1]["content"])],
        "next": "supervisor",
        "hops": 0,
    })
    return {"response": final_state["messages"][-1].content}

with mlflow.start_run(run_name="ch52_supervisor_eval"):
    result = mlflow.evaluate(
        data=evals_df,
        model=agent_fn,
        model_type="databricks-agent",   # the real Agent-Evaluation evaluator
    )

print(result.metrics)
# metrics surfaced by the Agent-Evaluation evaluator include
# Real metrics returned by the evaluator:
#   - judge_correctness/judge_relevance/judge_groundedness  (judge LLM scores)
#   - retrieval/precision_at_k, retrieval/recall_at_k
#   - response/llm_judged/*  (LLM-judged binary metrics)
#   - response/safety/*       (safety judge)
#   - agent/total_tokens, agent/cost (when token cost is tracked)
