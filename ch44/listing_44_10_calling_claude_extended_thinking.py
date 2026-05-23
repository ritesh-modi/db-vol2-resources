"""
Chapter 44, Listing 44.10 - Calling Claude with extended thinking enabled.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: extended thinking is an Anthropic-native feature. To reach it
from Databricks you need an External Model endpoint pointing at a
Claude model (Sonnet 4.6/4.7, Opus 4.7) and you must call it via the
provider's native shape, not the OpenAI-compatible adapter, since
`thinking` is not an OpenAI chat-completion field. The pattern below
uses Databricks Connect to invoke the Messages API directly; on the
pay-per-token Foundation Model endpoints in this workspace the
`thinking` parameter is silently dropped (or rejected, depending on
the model adapter).
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Calling Claude with extended thinking enabled via the Anthropic-native
# Messages API surface exposed through Databricks External Models.
import os, json, requests
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

CLAUDE_EXTERNAL_ENDPOINT = "<your-claude-external-endpoint>"   # name only
HOST  = os.environ["DATABRICKS_HOST"]
TOKEN = os.environ["DATABRICKS_TOKEN"]

# The Databricks gateway accepts the provider's native request body when
# the path is /serving-endpoints/<name>/invocations and the body shape
# matches Anthropic's Messages API.
body = {
    "max_tokens": 8000,
    "messages": [{
        "role": "user",
        "content": "Find the smallest integer n such that 7^n + 8^n is divisible by 57. Show working."
    }],
    "thinking": {
        "type": "enabled",
        "budget_tokens": 6000,           # hard cap on thinking stream
    },
    "temperature": 1.0,                  # extended thinking prefers T=1
}
r = requests.post(
    f"{HOST}/serving-endpoints/{CLAUDE_EXTERNAL_ENDPOINT}/invocations",
    headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
    json=body, timeout=120,
)
resp = r.json()

# The response content is a list of blocks:
#   [{"type": "thinking",  "thinking": "Let me try n=1... 7+8=15, not div..."},
#    {"type": "text",      "text":     "The smallest such n is 3."}]
answer, reasoning_trace = None, None
for block in resp.get("content", []):
    if block.get("type") == "thinking":
        reasoning_trace = block.get("thinking")
    elif block.get("type") == "text":
        answer = block.get("text")

print(answer)
# 'The smallest such n is 3.'

# Thinking tokens show up separately in Anthropic's usage block.
print(resp.get("usage"))
