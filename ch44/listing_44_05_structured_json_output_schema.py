"""
Chapter 44, Listing 44.5 - Structured JSON output: schema-enforced, parseable without try/except.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Structured JSON output: schema-enforced, parseable without try/except.
# Use the json_schema form with strict=true. The plain "json_object" form
# also works but the endpoint requires the literal word "json" somewhere
# in the messages, which is easy to forget; json_schema is more robust.
import json
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

schema = {
    "type": "json_schema",
    "json_schema": {
        "name": "retail_review_extract",
        "schema": {
            "type": "object",
            "properties": {
                "sentiment":    {"type": "string",
                                 "enum": ["positive", "negative", "neutral"]},
                "issue_type":   {"type": "string"},
                "severity":     {"type": "string",
                                 "enum": ["low", "medium", "high"]},
                "is_refund_requested": {"type": "boolean"},
                "mentioned_skus":      {"type": "array",
                                        "items": {"type": "string"}},
            },
            "required": ["sentiment", "issue_type", "severity",
                         "is_refund_requested", "mentioned_skus"],
            "additionalProperties": False,
        },
        "strict": True,
    },
}

resp = client.chat.completions.create(
    model="databricks-meta-llama-3-3-70b-instruct",
    messages=[
        {"role": "user",
         "content": ("Extract the fields from this review: "
                     "'Arrived broken, SKU A-1234, need a refund.'")}
    ],
    response_format=schema,
    temperature=0.0,
    max_tokens=200,
)

# Guaranteed parseable; no try/except needed under strict schema mode.
parsed = json.loads(resp.choices[0].message.content)
print(parsed)
# {'sentiment': 'negative', 'issue_type': 'damaged_on_arrival',
#  'severity': 'high', 'is_refund_requested': True,
#  'mentioned_skus': ['A-1234']}
