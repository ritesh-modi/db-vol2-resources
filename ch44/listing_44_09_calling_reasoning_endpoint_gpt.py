"""
Chapter 44, Listing 44.9 - Calling a reasoning endpoint.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: `reasoning_effort` and `max_completion_tokens` are reasoning-model
parameters (OpenAI o-series, GPT-5.4 reasoning, Anthropic extended
thinking). They flow through Foundation Model endpoints only when the
backing model exposes them. The pay-per-token endpoints on this
workspace as of 2026 (gemma, llama-3.3, gpt-oss-120b) reject these
fields with `unknown field "max_completion_tokens"`. Use an External
Model endpoint pointing at an OpenAI o-series model (or equivalent)
when you need genuine extended-reasoning behaviour.

The call SHAPE below is what you write once that endpoint is available.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Calling a reasoning endpoint. The key differences from a standard
# chat call are:
#   - reasoning_effort parameter (low, medium, high)
#   - max_completion_tokens replaces max_tokens (thinking + answer combined)
#   - temperature often fixed at 1 or omitted
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

REASONING_ENDPOINT = "<your-reasoning-endpoint-name>"   # External Model proxy

resp = client.chat.completions.create(
    model=REASONING_ENDPOINT,
    messages=[{
        "role": "user",
        "content": ("A retail store has 43 shirts, 17 hats, and 22 bags. "
                    "Hats are priced at 1.5x shirts, bags at 2x shirts. "
                    "Total revenue is 15,480 rupees. What is the shirt price? "
                    "Show working and give only the final number.")
    }],
    reasoning_effort="medium",           # low, medium, high
    max_completion_tokens=4000,          # thinking + answer combined
)

# The answer:
print(resp.choices[0].message.content)
# '180'

# The usage block shows thinking tokens as a separate field on supporting
# models (e.g. completion_tokens_details.reasoning_tokens on OpenAI).
print(resp.usage)

# For billing, reasoning_tokens count at the OUTPUT rate, same as visible
# output tokens. A reasoning call typically uses ~40x the output tokens
# of a standard chat call on the same prompt.
