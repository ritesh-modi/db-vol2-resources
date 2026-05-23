"""
Chapter 52, Listing 52.2 - Build the supervisor + its children with
LangGraph and `databricks_langchain`.

Children are realized as LangChain Tools that the supervisor LLM can
invoke. The supervisor itself is a LangGraph StateGraph whose entry
node is a ChatDatabricks call with SUPERVISOR_PROMPT as the system
message.
"""

from typing import Annotated, Literal, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.tools import tool

from databricks_langchain import (
    ChatDatabricks,
    GenieAgent,                      # Genie space as a callable agent
    UCFunctionToolkit,               # UC functions as LangChain tools
    DatabricksMultiServerMCPClient,  # multiple MCP servers, one client
)
from databricks_langchain.genie import GenieAgent as _GA  # explicit submodule too

from listing_52_01_supervisor_s_prompt_shape import SUPERVISOR_PROMPT


# ---------------------------------------------------------------------------
# 1) Children
# ---------------------------------------------------------------------------

# Genie child: wraps a Genie Space as a callable.
genie_agent = GenieAgent(
    genie_space_id="01ef1234567890abcdef",
    genie_agent_name="genie-retail-sales",
    description=(
        "Queries the retail sales warehouse. Use for: order status, "
        "refund history counts, transaction listings, revenue aggregates. "
        "Returns structured rows."
    ),
)

# UC function children: refund-processor is a UC function.
# Real catalog: main.retail.process_refund(order_id STRING, reason STRING)
uc_toolkit = UCFunctionToolkit(
    function_names=["main.retail.process_refund"],
)
uc_tools = uc_toolkit.tools

# Serving-endpoint children: intent-classifier + refund-extractor are
# already-deployed model-serving endpoints. We wrap them as tools that
# call `ChatDatabricks(endpoint=...)`.
intent_classifier = ChatDatabricks(endpoint="retail-intent-classifier")
refund_extractor = ChatDatabricks(endpoint="retail-refund-extractor")

@tool
def classify_intent(user_message: str) -> str:
    """Classify the customer's intent into order_status, refund_request, complaint, or other."""
    resp = intent_classifier.invoke([HumanMessage(content=user_message)])
    return resp.content

@tool
def extract_refund(complaint_text: str) -> dict:
    """Extract order_id, amount, and reason_text from a refund complaint."""
    resp = refund_extractor.invoke([HumanMessage(content=complaint_text)])
    return {"raw": resp.content}

# MCP child: shipping-tool is a Databricks-hosted MCP server.
mcp_client = DatabricksMultiServerMCPClient(
    connections={
        "shipping": {
            "url": "https://<workspace>.cloud.databricks.com/api/2.0/mcp/main/retail/shipping",
            "transport": "streamable_http",
        },
    },
)
# `mcp_client.get_tools()` returns a list of LangChain BaseTool instances,
# one per MCP-server-exposed tool (e.g. get_shipment_status, cancel_shipment).


# ---------------------------------------------------------------------------
# 2) Supervisor state + routing
# ---------------------------------------------------------------------------

CHILDREN = Literal[
    "genie-retail-sales",
    "intent-classifier",
    "refund-extractor",
    "shipping-tool",
    "refund-processor",
    "FINISH",
]


class SupervisorState(TypedDict):
    messages: Annotated[list, add_messages]
    next: str
    hops: int


supervisor_llm = ChatDatabricks(endpoint="databricks-claude-sonnet-4-5")


def supervisor_node(state: SupervisorState) -> dict:
    if state.get("hops", 0) >= 4:
        return {"next": "FINISH"}
    system = SystemMessage(content=SUPERVISOR_PROMPT)
    decision = supervisor_llm.invoke([system, *state["messages"]])
    # Parse the LLM's choice; chapter's prompt says: output ONLY the name.
    name = decision.content.strip().split()[0]
    if name not in {c for c in CHILDREN.__args__}:
        name = "FINISH"
    return {"next": name, "hops": state.get("hops", 0) + 1}


# ---------------------------------------------------------------------------
# 3) Wire the graph
# ---------------------------------------------------------------------------

graph = StateGraph(SupervisorState)
graph.add_node("supervisor", supervisor_node)
graph.add_node("genie-retail-sales", lambda s: {"messages": [AIMessage(content=genie_agent.invoke({"input": s["messages"][-1].content})["output"])]})
graph.add_node("intent-classifier",  lambda s: {"messages": [AIMessage(content=classify_intent.invoke(s["messages"][-1].content))]})
graph.add_node("refund-extractor",   lambda s: {"messages": [AIMessage(content=str(extract_refund.invoke(s["messages"][-1].content)))]})
graph.add_node("shipping-tool",      lambda s: {"messages": [AIMessage(content=str(mcp_client.get_tools()[0].invoke({"order_id": "A-1234"})))]})
graph.add_node("refund-processor",   lambda s: {"messages": [AIMessage(content=str(uc_tools[0].invoke({"order_id": "A-1234", "reason": "damaged"})))]})

graph.add_edge(START, "supervisor")
graph.add_conditional_edges(
    "supervisor",
    lambda s: s["next"],
    {
        "genie-retail-sales": "genie-retail-sales",
        "intent-classifier":  "intent-classifier",
        "refund-extractor":   "refund-extractor",
        "shipping-tool":      "shipping-tool",
        "refund-processor":   "refund-processor",
        "FINISH":             END,
    },
)
for child in ("genie-retail-sales", "intent-classifier", "refund-extractor",
              "shipping-tool", "refund-processor"):
    graph.add_edge(child, "supervisor")  # always return to supervisor after a child

retail_supervisor = graph.compile()
