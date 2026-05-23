"""
Chapter 44, Listing 44.7 - Log probabilities: convert to confidence and route accordingly.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Log probabilities: convert to confidence and route accordingly.
import math
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()


def escalate_to_fallback_endpoint(primary_resp):
    """Replace with the caller-side fallback shown in Listing 44.14."""
    print("(escalation hook — wire up a frontier model here)")


resp = client.chat.completions.create(
    model="databricks-meta-llama-3-3-70b-instruct",
    messages=[
        {"role": "system",
         "content": "Classify the sentiment as exactly one of: positive, negative, neutral."},
        {"role": "user",
         "content": "The delivery was fine I suppose, nothing special."}
    ],
    max_tokens=5,
    temperature=0.0,
    logprobs=True,
    top_logprobs=3,            # also return the top 3 alternatives per position
)

label = resp.choices[0].message.content.strip().lower()

# logprobs.content is a list, one entry per output token, each with a
# 'logprob' float (natural log of the chosen token's probability) and
# 'top_logprobs' listing the K highest alternatives.
logprobs = resp.choices[0].logprobs.content
first_token_lp = logprobs[0].logprob
confidence     = math.exp(first_token_lp)      # convert log-prob to probability

print(f"label={label}, confidence={confidence:.3f}")
# label=neutral, confidence=0.62  -> borderline, might want fallback

if confidence < 0.7:
    # Escalate to a more capable model. Section 44.8 covers the pattern.
    escalate_to_fallback_endpoint(resp)
