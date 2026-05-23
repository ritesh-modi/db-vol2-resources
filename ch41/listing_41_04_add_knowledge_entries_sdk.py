"""
Chapter 41, Listing 41.4 - Add knowledge entries to the space.

Extracted from the chapter generator script.

NOTE on the real Genie SDK shape (verified against databricks-sdk 0.110.0):
there is NO `w.genie.add_knowledge(...)` method. Knowledge — custom term
definitions and instructions — lives in the `instructions.text_instructions`
list of the `serialized_space` config. Each entry has a 32-char hex `id`
(server-validated) and a `content` field that is an array of markdown
strings.
"""

from _setup_chapter import bootstrap
bootstrap()


import uuid

# Knowledge entries are added by extending the `instructions.text_instructions`
# array in the space's serialized export. Each entry's `id` MUST be a 32-char
# lowercase hex string (uuid.uuid4().hex). `content` is an array of markdown
# strings (one element per paragraph).
knowledge_entries = [
    {
        "id": uuid.uuid4().hex,
        "content": [
            "A customer is 'active' if they placed at least one completed "
            "order in the last 90 days. Use the active_customers metric for "
            "any question about active customers rather than writing fresh SQL.",
        ],
    },
    {
        "id": uuid.uuid4().hex,
        "content": [
            "Our fiscal year starts February 1st. 'This quarter' means the "
            "current fiscal quarter; join to dim_date on fiscal_quarter for "
            "fiscal-period filters. Never assume the Gregorian calendar for "
            "fiscal-period questions.",
        ],
    },
    {
        "id": uuid.uuid4().hex,
        "content": [
            "An order is 'late' when shipped_date > expected_ship_date on "
            "gold_orders. expected_ship_date includes the two-day processing "
            "buffer the ops team negotiated with our fulfilment partners.",
        ],
    },
]
# Then apply:
#   serialized["instructions"]["text_instructions"].extend(knowledge_entries)
#   w.genie.update_space(space_id=<id>, serialized_space=json.dumps(serialized))
