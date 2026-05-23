"""
Chapter 44, Listing 44.8 - Four presets. Pick one by task; do not hand-tune per call.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: `seed` and `frequency_penalty`/`presence_penalty` are rejected by
the workspace's pay-per-token Foundation Model endpoints in 2026
(unknown field / must be equal to 0). Use them only when you've
provisioned an External Model endpoint whose backing provider supports
them (OpenAI / Anthropic / Bedrock). The presets below cover the
universally-portable parameters.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Four presets. Pick one by task; do not hand-tune per call.
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

# 1) Classification / extraction: deterministic, schema-enforced, tiny.
CLASSIFY = dict(
    temperature=0.0,
    max_tokens=80,
    response_format={"type":"json_schema","json_schema":{
        "name":"extract", "strict":True,
        "schema":{"type":"object","additionalProperties":False,
                  "properties":{"label":{"type":"string"}},
                  "required":["label"]}}},
)

# 2) Summarisation (production, reproducible): deterministic, bounded length.
SUMMARISE = dict(
    temperature=0.0,
    max_tokens=150,
    stop=["\n\n"],            # Llama / Gemma accept stop; gpt-oss-* does not.
)

# 3) RAG grounded answering: low temp for faithfulness, room for paragraph
#    output, logprobs on for downstream confidence checks.
RAG_ANSWER = dict(
    temperature=0.1,
    max_tokens=600,
    logprobs=True,
    top_logprobs=3,
)

# 4) Creative rewriting / brainstorming: variety. Penalties are skipped
#    here because Foundation Model endpoints reject non-zero frequency_
#    or presence_penalty; rely on a higher temperature instead.
CREATIVE = dict(
    temperature=0.9,
    max_tokens=400,
)

# Use them like this:
prompt = [{"role": "user", "content": "Classify: 'late delivery, refund please.'"}]
resp = client.chat.completions.create(
    model="databricks-meta-llama-3-3-70b-instruct",
    messages=prompt,
    **CLASSIFY,
)
print(resp.choices[0].message.content)
