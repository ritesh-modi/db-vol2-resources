"""
Chapter 41, Listing 41.9 - extracted listing (extended knowledge entries).

NOTE: there is no `w.genie.add_knowledge(...)` method (see Listing 41.4).
Knowledge entries belong inside `instructions.text_instructions` of the
serialized space. Each entry needs a 32-char hex UUID and a content list.
"""

from _setup_chapter import bootstrap
bootstrap()


import uuid

def _id(): return uuid.uuid4().hex

knowledge_entries = [
    {"id": _id(), "content": [
        "A customer is active if they placed at least one completed order in "
        "the last 90 days. Use the active_customers metric for any question "
        "about active counts."]},
    {"id": _id(), "content": [
        "Our fiscal year starts February 1st. 'This quarter' means the "
        "current fiscal quarter; join to dim_date on fiscal_quarter for "
        "fiscal-period filters."]},
    {"id": _id(), "content": [
        "An order is late when shipped_date > expected_ship_date on "
        "gold_orders. expected_ship_date includes the two-day processing "
        "buffer with our fulfilment partners."]},
    {"id": _id(), "content": [
        "Any gold_orders row with is_test_order = TRUE is a QA artifact. "
        "Always exclude test orders from revenue, orders, and customer counts."]},
    # ... eight more entries covering returns, cancellations, refunds,
    # product categories, customer segments, the five regions, the four
    # sales channels, and the two order-fulfilment modes.
]

# Then merge into the space:
#   serialized["instructions"]["text_instructions"].extend(knowledge_entries)
#   w.genie.update_space(space_id=<id>, serialized_space=json.dumps(serialized))
