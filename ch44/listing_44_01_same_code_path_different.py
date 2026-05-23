"""
Chapter 44, Listing 44.1 - Same code path, three different models. Only the endpoint name changes.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-sdk[openai]

NOTE: model availability depends on the workspace and region. The names
below use models that are widely available in 2026 (gemma-3, llama-3.3,
gpt-oss). On workspaces that have Claude / Gemini / GPT-5 endpoints
provisioned, substitute the endpoint names freely. The chapter point is
that the call shape is identical across models.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Same code path, three different models. Only the model name changes.
# The OpenAI-compatible client accepts plain dict messages and forwards
# every standard chat-completion kwarg straight through to the Databricks
# Foundation Model endpoint.
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

prompt = [{"role": "user", "content": "Summarize the sales trend in one sentence: ..."}]

# Cheap and fast: bulk classification or simple summaries.
resp_cheap = client.chat.completions.create(
    model="databricks-gemma-3-12b",
    messages=prompt,
    max_tokens=120,
)

# Workhorse: customer-facing summaries with moderate complexity.
resp_work = client.chat.completions.create(
    model="databricks-meta-llama-3-3-70b-instruct",
    messages=prompt,
    max_tokens=120,
)

# Frontier: reserved for the hardest reasoning; do not use by default.
resp_frontier = client.chat.completions.create(
    model="databricks-gpt-oss-120b",
    messages=prompt,
    max_tokens=120,
)

for r in (resp_cheap, resp_work, resp_frontier):
    print(r.choices[0].message.content, r.usage)
