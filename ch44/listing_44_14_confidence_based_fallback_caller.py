"""
Chapter 44, Listing 44.14 - Confidence-based fallback in the caller.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

NOTE: this pattern uses the chat-completion logprobs (Listing 44.7) to
make the routing decision. The two endpoint names below are placeholders
for the reader's primary (cheap) and fallback (expensive) chat endpoints.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Confidence-based fallback in the caller: the small fraction of
# low-confidence cases pay the frontier price; the rest ride the cheap
# primary.
import math
from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

PRIMARY_ENDPOINT  = "databricks-meta-llama-3-3-70b-instruct"   # cheap workhorse
FALLBACK_ENDPOINT = "databricks-gpt-oss-120b"                  # frontier


def classify(review_text: str, threshold: float = 0.7) -> str:
    primary = client.chat.completions.create(
        model=PRIMARY_ENDPOINT,
        messages=[
            {"role": "system",
             "content": "Classify the sentiment as exactly one of: positive, negative, neutral."},
            {"role": "user", "content": review_text},
        ],
        max_tokens=5, temperature=0.0,
        logprobs=True, top_logprobs=3,
    )
    label = primary.choices[0].message.content.strip().lower()
    conf  = math.exp(primary.choices[0].logprobs.content[0].logprob)
    if conf >= threshold:
        return label

    # Low confidence: escalate to the frontier fallback.
    fallback = client.chat.completions.create(
        model=FALLBACK_ENDPOINT,
        messages=[
            {"role": "system",
             "content": "Classify the sentiment as exactly one of: positive, negative, neutral."},
            {"role": "user", "content": review_text},
        ],
        max_tokens=5, temperature=0.0,
    )
    return fallback.choices[0].message.content.strip().lower()


# In production this is wrapped in a try/except that logs which branch
# fired, so the finance team can see the fallback rate and the bill
# breakdown.
if __name__ == "__main__":
    print(classify("The delivery was fine I suppose, nothing special."))
