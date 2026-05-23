"""
Chapter 45, Listing 45.23 - Validate every citation is well-formed and relevant.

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


# Validate every citation is well-formed and relevant.
import re
from databricks.sdk import WorkspaceClient

def validate_citations(result: dict) -> dict:
    answer   = result["answer"]
    chunks   = result["chunks"]
    n        = len(chunks)

    # 1) Structural validation: every [N] must be in range.
    bad_structural = []
    for m in re.finditer(r"\[(\d+)\]", answer):
        idx = int(m.group(1))
        if not (1 <= idx <= n):
            bad_structural.append(idx)

    # 2) Semantic validation (optional): ask a cheap model whether each
    #    sentence's citation supports it.
    def is_supported(claim: str, cited_idx: int) -> bool:
        chunk_text = chunks[cited_idx - 1]["chunk_text"]
        w = WorkspaceClient()
        resp = w.serving_endpoints.query(
            name="databricks-gemma-3-12b",   # cheap judge
            messages=[{
                "role": "user",
                "content": (
                    f"Does the passage support the claim? Answer yes or no.\n"
                    f"PASSAGE: {chunk_text}\n"
                    f"CLAIM: {claim}"
                )}],
            temperature=0.0,
            max_tokens=5,
        )
        return resp.choices[0]["message"]["content"].strip().lower().startswith("yes")

    # Simple sentence split; attach each sentence to its cited indices.
    weak_semantic = []
    for sent in re.split(r"(?<=[.!?])\s+", answer):
        cited = [int(m.group(1)) for m in re.finditer(r"\[(\d+)\]", sent)]
        for idx in cited:
            if 1 <= idx <= n and not is_supported(sent, idx):
                weak_semantic.append((sent, idx))

    return {
        "bad_structural": bad_structural,
        "weak_semantic":  weak_semantic,
        "ok": not bad_structural and not weak_semantic,
    }

# In production, run semantic validation only on high-risk domains
# (medical, legal, policy) because of the extra call per sentence.
