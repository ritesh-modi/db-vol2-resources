"""
Chapter 44, Listing 44.2 - Estimate cost before committing to a workload.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=...
    export DATABRICKS_TOKEN=...
    pip install databricks-sdk[openai]
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Estimate cost before committing to a workload. Replace the rate
# variables with whatever the vendor pricing page says on the day.
#
# Numbers from the usage block are authoritative; do not estimate token
# counts in a spreadsheet if you can measure them on a sample instead.

from databricks.sdk import WorkspaceClient
w      = WorkspaceClient()
client = w.serving_endpoints.get_open_ai_client()

# Replace with a representative slice of your real workload.
representative_sample = [
    "Customer ordered a blue shirt, size M, returned with the tag intact.",
    "Order #4521 shipped via FedEx; expected delivery on the 14th.",
    # ... pull twenty rows from your actual table for an honest sample.
]

# 1) Measure: run a representative slice and capture the usage.
sample_in, sample_out, n = 0, 0, 0
for text in representative_sample:
    resp = client.chat.completions.create(
        model="databricks-meta-llama-3-3-70b-instruct",
        messages=[{"role": "user", "content": f"Summarize: {text}"}],
        max_tokens=150,
    )
    sample_in  += resp.usage.prompt_tokens
    sample_out += resp.usage.completion_tokens
    n += 1

avg_in  = sample_in  / max(n, 1)
avg_out = sample_out / max(n, 1)

# 2) Plug in current rates from the vendor's pricing page.
INPUT_RATE_PER_1M  = 0.0   # fill from vendor pricing page on the day
OUTPUT_RATE_PER_1M = 0.0   # fill from vendor pricing page on the day

per_call_cost = (
    avg_in  * INPUT_RATE_PER_1M  / 1_000_000 +
    avg_out * OUTPUT_RATE_PER_1M / 1_000_000
)

# 3) Multiply by volume to get the daily or monthly bill.
calls_per_day = 100_000
daily_cost    = per_call_cost * calls_per_day

print(f"avg input tokens:  {avg_in:.0f}")
print(f"avg output tokens: {avg_out:.0f}")
print(f"per-call cost:     {per_call_cost:.6f}")
print(f"daily cost:        {daily_cost:.2f}")
