"""
Chapter 44, Listing 44.6 - Streaming: consume the server-sent events as they arrive.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Streaming: consume the server-sent events as they arrive.
# Pass `stream=True` to the OpenAI-compatible client; the return value
# becomes an iterator of partial chunks. Each chunk's delta.content
# holds the text appended since the last chunk.
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

stream = client.chat.completions.create(
    model="databricks-meta-llama-3-3-70b-instruct",
    messages=[{"role": "user",
               "content": "Write a short paragraph about Bangalore in autumn."}],
    max_tokens=300,
    temperature=0.7,
    stream=True,
)

# Reasoning models stream a list of blocks per chunk (thinking + text);
# plain chat models stream a single string. The block below handles both.
assembled = []
for chunk in stream:
    delta = chunk.choices[0].delta.content
    if delta is None:
        continue
    if isinstance(delta, list):
        for block in delta:
            if block.get("type") == "text":
                text = block.get("text", "")
                print(text, end="", flush=True)
                assembled.append(text)
    else:
        print(delta, end="", flush=True)   # render token-by-token in the UI
        assembled.append(delta)

full_text = "".join(assembled)
# Use full_text for logging, inference table, evaluation.
