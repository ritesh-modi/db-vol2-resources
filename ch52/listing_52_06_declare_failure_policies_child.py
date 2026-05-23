"""
Chapter 52, Listing 52.6 - Failure policies per child.

Failure behavior is encoded in the LangGraph state machine using
either try/except inside the child node + a conditional edge to a
fallback, or LangChain `RunnableWithFallbacks` for inline retry+fallback
on a single tool invocation, or LangGraph `Send` for fan-out with
first-completed selection.
"""

from typing import Annotated, Literal, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import AIMessage, HumanMessage
from langchain_core.runnables import RunnableLambda, RunnableWithFallbacks


class State(TypedDict):
    messages: Annotated[list, add_messages]
    error: str | None
    next: str


# Pattern 1 — try/except inside a child node, set state.error on failure.
def shipping_tool_with_fallback(state: State) -> dict:
    try:
        # The real MCP call, with a 5-second timeout enforced by the
        # underlying httpx client the MCP adapter uses.
        from listing_52_02_registering_children_each_has import mcp_client
        tools = mcp_client.get_tools()
        get_status = next(t for t in tools if t.name == "get_shipment_status")
        result = get_status.invoke({"order_id": "A-1234"})
        return {"messages": [AIMessage(content=str(result))], "error": None}
    except Exception as e:
        # Route to the fallback child by setting state.next.
        return {"error": str(e), "next": "genie-retail-sales"}


# Pattern 2 — RunnableWithFallbacks for inline retry+fallback on a
# single Runnable. Useful for LLM children where a transient timeout
# can be silently retried before bubbling up.
from databricks_langchain import ChatDatabricks

primary = ChatDatabricks(endpoint="retail-refund-extractor")
backup  = ChatDatabricks(endpoint="databricks-claude-sonnet-4-5")

refund_extractor_with_fallback = primary.with_fallbacks(
    fallbacks=[backup],
    exceptions_to_handle=(TimeoutError, ConnectionError),
)


# Pattern 3 — conditional edge that routes refund-extractor's
# "no extractable refund info" output back to the supervisor with
# instructions to ask the user.
def route_after_refund_extractor(state: State) -> Literal["supervisor", "ask_user"]:
    last = state["messages"][-1].content
    if "no order_id" in last.lower() or "insufficient" in last.lower():
        return "ask_user"
    return "supervisor"


# Wire these into the graph defined in 52.2. The supervisor builder
# (listing_52_02_supervisor_with_children.py) is the single source of
# truth for the graph; this file only adds the conditional edges and
# replaces the two child nodes with their fallback-aware variants.
