"""
Chapter 44, Listing 44.4 - max_tokens plus stop sequences to get a clean, bounded response.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# max_tokens plus stop sequences to get a clean, bounded response.
# Note: not every model accepts `stop`; the gpt-oss-* family rejects it.
# Llama and Gemma accept it.
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

resp = client.chat.completions.create(
    model="databricks-meta-llama-3-3-70b-instruct",
    messages=[
        {"role": "system",
         "content": "You answer only the question. Do not repeat or explain."},
        {"role": "user",
         "content": "List three retail SKU categories, comma-separated."}
    ],
    max_tokens=30,
    stop=["\n\n", "END"],          # halt on double newline or the word END
    temperature=0.0,
)

print(resp.choices[0].message.content)
# Expected (roughly): "Apparel, Home Goods, Electronics"

# finish_reason tells you which limit fired:
print(resp.choices[0].finish_reason)
# 'stop'   -> hit one of the stop sequences cleanly
# 'length' -> truncated at max_tokens; consider raising
# 'tool_calls' -> model wants to call a tool instead
