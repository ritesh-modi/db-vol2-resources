"""
Chapter 44, Listing 44.11 - Same prompt, three models. The reasoning model
is the only one that gets the answer right consistently on this class of
problem.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: the third model needs to be an actual reasoning endpoint that
accepts `reasoning_effort` + `max_completion_tokens`. On a workspace
without one, the call below errors with `unknown field
"max_completion_tokens"`. Provision an External Model endpoint pointing
at an OpenAI o-series, GPT-5.4 reasoning, or Anthropic extended-thinking
model and put its name in REASONING_ENDPOINT.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Same prompt, three models. The reasoning model is the only one
# that gets the answer right consistently on this class of problem.
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

REASONING_ENDPOINT = "<your-reasoning-endpoint-name>"

QUESTION = ("A train 180 meters long crosses a pole in 12 seconds. "
            "Another train of the same speed but 240 meters long "
            "starts from the same spot 90 seconds later, in the same "
            "direction. When does the second train overtake the first?")

for endpoint, params in [
    ("databricks-gemma-3-12b",                dict(max_tokens=300, temperature=0.0)),
    ("databricks-meta-llama-3-3-70b-instruct", dict(max_tokens=400, temperature=0.0)),
    (REASONING_ENDPOINT,                       dict(max_completion_tokens=4000,
                                                    reasoning_effort="medium")),
]:
    resp = client.chat.completions.create(
        model=endpoint,
        messages=[{"role": "user", "content": QUESTION}],
        **params,
    )
    answer = resp.choices[0].message.content
    usage  = resp.usage
    print(f"\n== {endpoint} ==")
    print(answer[:200])
    print("tokens:", usage)

# Typical observations on a run like this:
#   Small model:        produces an answer; occasionally off by the time offset.
#   Workhorse:          gets the right speed but may misstate the overtake time.
#   Reasoning model:    tracks the two-train relative motion through the
#                       thinking stream and reliably returns the exact answer.
# Token totals roughly in the ratio 1 : 2 : 30 from small to reasoning.
