"""
Chapter 44, Listing 44.3 - Three temperatures on the same prompt.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

NOTE on reproducibility: the `seed` parameter is an OpenAI/Anthropic
feature; the Databricks Foundation Model endpoints used here (gemma,
llama, gpt-oss) reject it with `unknown field "seed"` as of 2026.
For reproducible-enough output, set `temperature=0.0` and accept that
two calls may still differ slightly at the tokenizer boundary. If you
need bitwise reproducibility, pin to an External Model endpoint whose
backing provider supports seed (OpenAI / Anthropic via External Models).
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Three temperatures on the same prompt. Run each twice to see the
# effect. Temperature 0 gives near-identical outputs; 1 gives variety.
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

prompt = [{"role": "user",
           "content": "Summarize in one sentence: the coffee machine is broken."}]

MODEL = "databricks-meta-llama-3-3-70b-instruct"

# Deterministic: production classification, extraction, retrieval grounding.
r0 = client.chat.completions.create(
    model=MODEL, messages=prompt, temperature=0.0, max_tokens=40,
)

# Moderate creativity: open-ended summaries, some variation acceptable.
r_mid = client.chat.completions.create(
    model=MODEL, messages=prompt, temperature=0.5, max_tokens=40,
)

# High creativity: brainstorming, creative rewrites.
r_creative = client.chat.completions.create(
    model=MODEL, messages=prompt, temperature=1.0, max_tokens=40,
)

for tag, r in [("0.0", r0), ("0.5", r_mid), ("1.0", r_creative)]:
    print(f"temp={tag:>3}:", r.choices[0].message.content)
