"""
Chapter 45, Listing 45.1 - Step 1: ask the question cold. No retrieval, no context.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install pyspark databricks-sdk

NOTE: this listing provisions or calls managed cloud resources
(endpoints, monitors, feature tables, vector indexes, or similar).
Expect cost for anything long-lived; clean up after use.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Step 1: ask the question cold. No retrieval, no context.
# The model has never seen this retailer's policy, so it guesses.

from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

QUESTION = ("I bought headphones from Contoso Retail three weeks ago. "
            "Can I still return them if I opened the box but barely used them?")

resp = w.serving_endpoints.query(
    name="databricks-meta-llama-3-3-70b-instruct",
    messages=[{"role": "user", "content": QUESTION}],
    temperature=0.0,
    max_tokens=200,
)
print("=== Without retrieval ===")
print(resp.choices[0]["message"]["content"])

# Typical cold output (confident, specific, and entirely made up):
# Contoso Retail allows returns within 30 days of purchase for any unused
# item in its original packaging. Headphones that have been opened may
# still be returned as long as they remain in working condition. A 15%
# restocking fee typically applies to opened electronics...

# Step 2: retrieve the actual policy passages, then ask the same question.
POLICY_CHUNKS = [
    "Electronics returns are accepted within 14 days of delivery. "
    "The item must be in its original packaging and sealed. "
    "Opened electronics are final sale and cannot be returned.",

    "For damaged items, report within 48 hours of delivery. "
    "Damaged electronics may be exchanged for an identical item, "
    "but refunds are not issued for opened packaging.",
]

grounded_prompt = [
    {"role": "system", "content":
        "Answer using only the passages in <context>. "
        "If the passages do not cover the question, say so. "
        "Cite the passage index you relied on as [1], [2], etc."},
    {"role": "user", "content":
        "<context>\n"
        + "\n".join(f"[{i+1}] {c}" for i, c in enumerate(POLICY_CHUNKS))
        + "\n</context>\n\n"
        + f"Question: {QUESTION}"},
]

resp = w.serving_endpoints.query(
    name="databricks-meta-llama-3-3-70b-instruct",
    messages=grounded_prompt,
    temperature=0.0,
    max_tokens=200,
)
print("\n=== With retrieval ===")
print(resp.choices[0]["message"]["content"])

# Typical grounded output (correct, specific, cited):
# No. According to passage [1], electronics returns are only accepted within
# 14 days of delivery, and opened electronics are final sale. Three weeks is
# past the 14-day window, and the box has been opened, so the return does
# not qualify under the stated policy.
