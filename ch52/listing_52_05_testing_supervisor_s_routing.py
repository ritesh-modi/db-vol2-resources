"""
Chapter 52, Listing 52.5 - Test the supervisor's routing offline.

Invoke the LangGraph-compiled supervisor directly with a synthetic
user turn, then inspect the message trace it returns to confirm the
right child was called first.
"""

from langchain_core.messages import HumanMessage
from listing_52_02_registering_children_each_has import retail_supervisor


# (turn, expected_first_child_called)
test_cases = [
    ("What's the status of order A-1234?",          "shipping-tool"),
    ("Can I get a refund on my headphones?",        "refund-extractor"),
    ("How many refunds did we process last month?", "genie-retail-sales"),
    ("I'm really upset about my delivery.",         "intent-classifier"),
    ("Can you help me?",                            "FINISH"),     # ask user
    ("What's the weather?",                         "FINISH"),     # refuse
    # ... 44 more
]

failed = []
for (turn, expected) in test_cases:
    # LangGraph invocation: returns the final state, including the
    # full message history. The first non-supervisor node visited is
    # what we compare against expected.
    final_state = retail_supervisor.invoke({
        "messages": [HumanMessage(content=turn)],
        "next": "supervisor",
        "hops": 0,
    })

    # Walk the recorded trace via .get_state_history() OR inspect the
    # supervisor's 'next' decisions. For simple offline testing, peek
    # at the first routing decision by re-running the supervisor node
    # in isolation:
    from listing_52_02_registering_children_each_has import supervisor_node
    decision = supervisor_node({"messages": [HumanMessage(content=turn)], "hops": 0})
    first_child = decision["next"]
    if first_child != expected:
        failed.append((turn, expected, first_child))

print(f"Routing accuracy: {1 - len(failed)/len(test_cases):.1%}")
for t, e, a in failed:
    print(f"  MISROUTED: {t[:60]}  expected={e}  actual={a}")
